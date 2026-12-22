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
        private StreetMouseLook mouseLook;
        private Vector3 drive, followOffset;
        private float yaw, pitch, verticalSpeed, boom, turnRate, runBlend;

        public void Initialize(Transform model, Camera view)
        {
            body = GetComponent<CharacterController>();
            visual = model;
            cameraView = view;
            visual.rotation = Quaternion.identity;
            cameraView.orthographic = false;
            cameraView.nearClipPlane = 0.06f;
            yaw = -6f;
            pitch = 7.4f;
            drive = followOffset = Vector3.zero;
            verticalSpeed = turnRate = runBlend = 0f;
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
            Vector2 move = new Vector2(Axis(KeyCode.D, KeyCode.A), Axis(KeyCode.W, KeyCode.S));
            Vector2 look = mouseLook.Read();
            bool jog = Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift);
            Advance(move, look.x, look.y, jog, Time.deltaTime, true);
        }

        private void ReleaseInput()
        {
            drive = Vector3.zero;
            if (mouseLook) mouseLook.Release();
        }

        private void OnDisable() => ReleaseInput();
        private void OnApplicationFocus(bool focused) { if (!focused) ReleaseInput(); }
        private void OnApplicationPause(bool paused) { if (paused) ReleaseInput(); }

        // The route supplies exact input fractions and may rotate with zero elapsed time.
        public void Step(Vector2 input, float yawDelta, float pitchDelta, bool jog, float delta) =>
            Advance(input, yawDelta, pitchDelta, jog, delta, false);

        private void Advance(Vector2 input, float yawDelta, float pitchDelta, bool jog, float delta, bool manual)
        {
            if (!body || !body.enabled || !gameObject.activeInHierarchy || !visual || !cameraView || delta < 0f) return;
            yaw = Mathf.Repeat(yaw + yawDelta, 360f);
            pitch = Mathf.Clamp(pitch + pitchDelta, -22f, 30f);
            if (delta > 0f)
            {
                input = Vector2.ClampMagnitude(input, 1f);
                Vector3 velocity = Quaternion.Euler(0f, yaw, 0f) * new Vector3(input.x, 0f, input.y)
                    * (jog ? JogSpeed : WalkSpeed);
                if (manual)
                {
                    float rate = Vector3.Dot(velocity, drive) < drive.sqrMagnitude ? 20f : 11f;
                    drive = Vector3.MoveTowards(drive, velocity, rate * delta);
                    velocity = drive;
                }
                Vector3 start = transform.position;
                if (body.isGrounded && verticalSpeed < 0f) verticalSpeed = -2f;
                verticalSpeed = Mathf.Max(-35f, verticalSpeed - 20f * delta);
                body.Move((velocity + Vector3.up * verticalSpeed) * delta);
                FollowTravel(transform.position - start, delta);
            }
            PlaceCamera(delta);
        }

        private void FollowTravel(Vector3 travel, float dt)
        {
            float decay = Mathf.Exp(-13f * dt);
            float weight = (1f - decay) / (13f * dt);
            followOffset = Vector3.ClampMagnitude(followOffset * decay - travel * weight, 0.28f);
            travel.y = 0f;
            float speed = travel.magnitude / dt;
            float run = Mathf.InverseLerp(WalkSpeed + 0.05f, JogSpeed, speed);
            runBlend = Mathf.Lerp(runBlend, run, 1f - Mathf.Exp(-6f * dt));
            if (speed < 0.04f)
            {
                turnRate = 0f;
                return;
            }
            float target = Mathf.Atan2(travel.x, travel.z) * Mathf.Rad2Deg;
            float facing = Mathf.SmoothDampAngle(visual.eulerAngles.y, target, ref turnRate, 0.09f, 900f, dt);
            visual.rotation = Quaternion.Euler(0f, facing, 0f);
        }

        private void PlaceCamera(float dt)
        {
            Vector3 pivot = transform.TransformPoint(body.center + Vector3.up * (body.height * 0.3f));
            Quaternion rotation = Quaternion.Euler(pitch, yaw, 0f);
            // Sweep the full offset from the live pivot so follow lag cannot carry the camera through a wall.
            Vector3 offset = rotation * new Vector3(Shoulder, 0f, -Distance - 0.24f * runBlend) + followOffset;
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
            boom = Mathf.Min(limit, Mathf.Lerp(boom, length, 1f - Mathf.Exp(-9f * dt)));
            bool visible = boom > (visual.gameObject.activeSelf ? 0.75f : 0.86f);
            if (visual.gameObject.activeSelf != visible) visual.gameObject.SetActive(visible);
            cameraView.transform.SetPositionAndRotation(pivot + direction * boom, rotation);
        }
    }
}
