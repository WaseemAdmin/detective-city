using UnityEngine;

namespace DetectiveCity
{
    // Original distant cart and wind bed. Rain and hoof recordings are separate Resources assets.
    internal static class BellAudioClips
    {
        const int SampleRate = 24000;

        internal static AudioClip Street(BellStreet street)
        {
            float[] samples = FilteredNoise(8, 1791, .028f, .035f, .16f);
            // Sparse low timber rattles beyond the close mingle with the wind.
            var random = new System.Random(902);
            for (int i = 0; i < 9; i++)
            {
                float weight = Mathf.Lerp(.08f, .21f, (float)random.NextDouble());
                Pulse(samples, random.Next(samples.Length), .077f, 80 + random.Next(90), weight);
            }
            return Clip(street, "Bell distant street", samples);
        }

        static float[] FilteredNoise(int seconds, int seed, float rate, float high, float bass)
        {
            float[] samples = new float[seconds * SampleRate];
            float low = 0;
            // Prime the filter with the same sequence so the loop seam has no reset transient.
            for (int pass = 0; pass < 2; pass++)
            {
                var random = new System.Random(seed);
                for (int i = 0; i < samples.Length; i++)
                {
                    float noise = (float)random.NextDouble() * 2 - 1;
                    low += rate * (noise - low);
                    samples[i] = (noise - low) * high + low * bass;
                }
            }
            return samples;
        }

        static void Pulse(float[] samples, int start, float seconds, float frequency, float gain)
        {
            int length = (int)(seconds * SampleRate);
            for (int i = 0; i < length; i++)
            {
                float phase = i / (float)length;
                float envelope = Mathf.Min(1, 40 * phase) * (1 - phase) * Mathf.Exp(-5 * phase);
                samples[(start + i) % samples.Length] += gain * envelope
                    * Mathf.Sin(2 * Mathf.PI * frequency * i / SampleRate);
            }
        }

        static AudioClip Clip(BellStreet street, string name, float[] samples)
        {
            var clip = AudioClip.Create(name, samples.Length, 1, SampleRate, false);
            street.Own(clip);
            clip.SetData(samples, 0);
            return clip;
        }
    }
}
