using UnityEngine;

namespace DetectiveCity
{
    [RequireComponent(typeof(CharacterController))]
    public sealed class StreetWalker : MonoBehaviour
    {
        public bool AutoDrive;

        private const float WalkSpeed = 1.8f, JogSpeed = 3.8f;
        private const float Distance = 3.2f, Shoulder = 0.77f;
        private readonly RaycastHit[] hits = new RaycastHit[24];
        private CharacterController body;
        private Transform visual;
        private Camera cameraView;
        private float yaw, pitch, verticalSpeed, boom;
        private Vector2 lastMouse;
        private bool dragging;

        public void Initialize(Transform model, Camera view)
        {
            body = GetComponent<CharacterController>();
            visual = model;
            cameraView = view;
            visual.rotation = Quaternion.identity;
            cameraView.orthographic = false;
            cameraView.nearClipPlane = 0.06f;
            yaw = -6f;
            verticalSpeed = 0f;
            pitch = 6.8f;
            boom = Mathf.Sqrt(Distance * Distance + Shoulder * Shoulder);
            dragging = false;
            PlaceCamera(0f);
        }

        private static float Axis(KeyCode positive, KeyCode negative) =>
            (Input.GetKey(positive) ? 1f : 0f) - (Input.GetKey(negative) ? 1f : 0f);

        private void Update()
        {
            if (AutoDrive || !Application.isFocused || !body)
            {
                dragging = false;
                return;
            }

            float dt = Time.deltaTime;
            Vector2 move = new Vector2(Axis(KeyCode.D, KeyCode.A), Axis(KeyCode.W, KeyCode.S));
            Vector2 look = new Vector2(Axis(KeyCode.RightArrow, KeyCode.LeftArrow),
                Axis(KeyCode.DownArrow, KeyCode.UpArrow)) * (105f * dt);
            Vector2 mouse = Input.mousePosition;
            if (Input.GetMouseButtonDown(0))
            {
                dragging = true;
                lastMouse = mouse;
            }
            if (!Input.GetMouseButton(0)) dragging = false;
            if (dragging) look += new Vector2(mouse.x - lastMouse.x, lastMouse.y - mouse.y) * 0.18f;
            lastMouse = mouse;
            Step(move, look.x, look.y, Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift), dt);
        }

        private void OnDisable() => dragging = false;
        private void OnApplicationFocus(bool focused) => dragging = false;

        // Input is right/forward, look deltas are degrees, delta is seconds.
        public void Step(Vector2 input, float yawDelta, float pitchDelta, bool jog, float delta)
        {
            if (!body || !body.enabled || !gameObject.activeInHierarchy || !visual || !cameraView || delta < 0f) return;
            yaw = Mathf.Repeat(yaw + yawDelta, 360f);
            pitch = Mathf.Clamp(pitch + pitchDelta, -22f, 30f);
            input = Vector2.ClampMagnitude(input, 1f);
            Vector3 velocity = Quaternion.Euler(0f, yaw, 0f) * new Vector3(input.x, 0f, input.y)
                * (jog ? JogSpeed : WalkSpeed);
            Vector3 start = transform.position;
            if (delta > 0f)
            {
                if (body.isGrounded && verticalSpeed < 0f) verticalSpeed = -2f;
                verticalSpeed = Mathf.Max(-35f, verticalSpeed - 20f * delta);
                body.Move((velocity + Vector3.up * verticalSpeed) * delta);
            }
            Vector3 travel = transform.position - start;
            travel.y = 0f;
            if (travel.sqrMagnitude > 0.000001f)
                visual.rotation = Quaternion.RotateTowards(visual.rotation, Quaternion.LookRotation(travel), 600f * delta);
            PlaceCamera(delta);
        }

        private void PlaceCamera(float dt)
        {
            Vector3 pivot = transform.TransformPoint(body.center + Vector3.up * (body.height * 0.3f));
            Quaternion rotation = Quaternion.Euler(pitch, yaw, 0f);
            Vector3 offset = rotation * new Vector3(Shoulder, 0f, -Distance);
            float length = offset.magnitude;
            Vector3 direction = offset / length;
            int count = Physics.SphereCastNonAlloc(pivot, 0.18f, direction, hits, length,
                Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            float limit = count == hits.Length ? 0f : length;
            for (int i = 0; i < count; i++)
            {
                if (hits[i].collider.transform.IsChildOf(transform)) continue;
                limit = Mathf.Min(limit, Mathf.Max(0f, hits[i].distance - 0.04f));
            }
            // Pull in immediately. Ease out along the tested ray, including the shoulder offset.
            boom = Mathf.Min(limit, boom + 4f * dt);
            if (visual.gameObject.activeSelf != (boom > 0.79f)) visual.gameObject.SetActive(boom > 0.79f);
            cameraView.transform.SetPositionAndRotation(pivot + direction * boom, rotation);
        }
    }
}
