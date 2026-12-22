using UnityEngine;

namespace DetectiveCity
{
    [RequireComponent(typeof(CharacterController))]
    public sealed class StreetWalker : MonoBehaviour
    {
        public bool AutoDrive;

        private const float WalkSpeed = 1.8f, JogSpeed = 3.8f;
        private const float Distance = 3.22f, Shoulder = 0.95f;
        private readonly RaycastHit[] hits = new RaycastHit[24];
        private CharacterController body;
        private Transform visual;
        private Camera cameraView;
        private float yaw, pitch, verticalSpeed, boom;
        private StreetMouseLook mouseLook;
        private Vector2 drive;
        private float pace;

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
            pitch = 7.4f;
            boom = Mathf.Sqrt(Distance * Distance + Shoulder * Shoulder);
            if (!TryGetComponent(out mouseLook))
                mouseLook = gameObject.AddComponent<StreetMouseLook>();
            PlaceCamera(0f);
        }

        private static float Axis(KeyCode positive, KeyCode negative) =>
            (Input.GetKey(positive) ? 1f : 0f) - (Input.GetKey(negative) ? 1f : 0f);

        private void Update()
        {
            if (AutoDrive || !Application.isFocused || !body)
            {
                ReleaseInput();
                return;
            }

            float dt = Time.deltaTime;
            Vector2 move = new Vector2(Axis(KeyCode.D, KeyCode.A), Axis(KeyCode.W, KeyCode.S));
            Vector2 look = mouseLook.Read();
            drive = Vector2.MoveTowards(drive, Vector2.ClampMagnitude(move, 1), 7.5f * dt);
            bool jog = Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift);
            pace = Mathf.MoveTowards(pace, jog ? 1 : 0, dt * 4);
            // Ramp the speed here so the repeatable route can still issue exact steps.
            float speed = Mathf.Lerp(WalkSpeed, JogSpeed, pace);
            Step(drive * (speed / JogSpeed), look.x, look.y, true, dt);
        }

        private void ReleaseInput()
        {
            drive = Vector2.zero;
            pace = 0;
            if (mouseLook) mouseLook.Release();
        }

        private void OnDisable() => ReleaseInput();
        private void OnApplicationFocus(bool focused) { if (!focused) ReleaseInput(); }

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
