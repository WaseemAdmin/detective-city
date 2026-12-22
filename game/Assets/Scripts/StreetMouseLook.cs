using UnityEngine;

namespace DetectiveCity
{
    [DisallowMultipleComponent]
    public sealed class StreetMouseLook : MonoBehaviour
    {
        [SerializeField, Min(0f)] private float sensitivity = 2f;
        [SerializeField, Min(0f)] private float smoothingSeconds = 0.035f;
        private bool requested, locked;
        private float deadline;
        private Vector2 remaining;

        // Call once per manual Update. Returns yaw and pitch increments in degrees.
        public Vector2 Read()
        {
            if (!isActiveAndEnabled || !Application.isFocused || Input.GetKeyDown(KeyCode.Escape))
            {
                Release();
                return Vector2.zero;
            }

            if (!requested)
            {
                if (Input.GetMouseButtonDown(0) &&
                    new Rect(0, 0, Screen.width, Screen.height).Contains(Input.mousePosition))
                {
                    requested = true;
                    deadline = Time.unscaledTime + 1f;
                    Cursor.lockState = CursorLockMode.Locked;
                }
                return Vector2.zero;
            }

            if (Cursor.lockState != CursorLockMode.Locked)
            {
                if (locked || Time.unscaledTime >= deadline) Release();
                return Vector2.zero;
            }

            if (!locked)
            {
                locked = true;
                Cursor.visible = false;
                return Vector2.zero; // Discard the capture/recentering sample.
            }

            Vector2 motion = new Vector2(Input.GetAxisRaw("Mouse X"),
                -Input.GetAxisRaw("Mouse Y")) * sensitivity;
            return Filter(motion, Time.unscaledDeltaTime);
        }

        internal Vector2 Filter(Vector2 motion, float seconds)
        {
            Vector2 total = remaining + motion;
            if (smoothingSeconds <= 0f)
            {
                remaining = Vector2.zero;
                return total;
            }

            // Integrate a first-order filter over an interval of uniform mouse motion.
            float x = Mathf.Max(0, seconds) / smoothingSeconds;
            float decay = Mathf.Exp(-x);
            float retained = x < .001f ? 1 - .5f * x : (1 - decay) / x;
            remaining = remaining * decay + motion * retained;
            return total - remaining;
        }

        public void Release()
        {
            remaining = Vector2.zero;
            if (!requested) return;
            requested = locked = false;
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;
        }

        private void OnDisable() => Release();
        private void OnApplicationFocus(bool focused) { if (!focused) Release(); }
        private void OnApplicationPause(bool paused) { if (paused) Release(); }
    }
}
