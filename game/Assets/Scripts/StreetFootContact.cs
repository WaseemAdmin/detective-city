using UnityEngine;
using UnityEngine.Rendering;

namespace DetectiveCity
{
    internal sealed class StreetFootContact
    {
        readonly Transform ankle, toe;
        readonly MeshRenderer shadow;
        readonly MaterialPropertyBlock tint = new();
        internal Vector3 AnklePosition => ankle.position;
        public float SoleHeight => Mathf.Min(ankle.position.y - .131f, toe.position.y - .045f);

        public StreetFootContact(Transform ankle, Transform toe, Material material)
        {
            this.ankle = ankle;
            this.toe = toe;
            var quad = GameObject.CreatePrimitive(PrimitiveType.Quad);
            quad.name = "Shoe contact";
            quad.transform.SetParent(ankle.root, false);
            quad.GetComponent<Collider>().enabled = false;
            quad.transform.localScale = new Vector3(.31f, .53f, 1);
            shadow = quad.GetComponent<MeshRenderer>();
            shadow.sharedMaterial = material;
            shadow.shadowCastingMode = ShadowCastingMode.Off;
            shadow.receiveShadows = false;
        }

        public void Place()
        {
            Vector3 origin = Vector3.Lerp(ankle.position, toe.position, .55f);
            origin.y = SoleHeight + .14f;
            if (!Physics.Raycast(origin, Vector3.down, out RaycastHit hit, .35f,
                Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore) || hit.normal.y < .8f)
            {
                shadow.enabled = false;
                return;
            }
            float weight = Mathf.Clamp01(1 - (hit.distance - .14f) / .17f);
            Vector3 forward = Vector3.ProjectOnPlane(toe.position - ankle.position, hit.normal);
            if (forward.sqrMagnitude < .00001f) forward = ankle.root.forward;
            shadow.transform.SetPositionAndRotation(hit.point + hit.normal * .004f,
                Quaternion.LookRotation(-hit.normal, forward));
            tint.SetColor("_BaseColor", new Color(.04f, .024f, .018f, .51f * weight));
            shadow.SetPropertyBlock(tint);
            shadow.enabled = weight > 0 && ankle.gameObject.activeInHierarchy;
        }
    }
}
