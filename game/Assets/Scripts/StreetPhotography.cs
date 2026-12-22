using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace DetectiveCity
{
    internal static class StreetPhotography
    {
        public static void Configure(Camera camera, StreetScene owner)
        {
            var data = camera.GetUniversalAdditionalCameraData();
            data.SetRenderer(1);
            data.renderPostProcessing = true;
            data.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing;
            data.antialiasingQuality = AntialiasingQuality.High;
            var volume = camera.gameObject.AddComponent<Volume>();
            volume.isGlobal = true;
            var profile = volume.profile;
            var grading = profile.Add<ColorAdjustments>();
            grading.contrast.Override(9);
            grading.saturation.Override(-12);
            grading.postExposure.Override(.22f);
            var tone = profile.Add<Tonemapping>();
            tone.mode.Override(TonemappingMode.Neutral);
            var lens = profile.Add<Vignette>();
            lens.intensity.Override(.17f);
            lens.smoothness.Override(.62f);
            foreach (var component in profile.components) owner.Own(component);
            owner.Own(profile);
        }
    }
}
