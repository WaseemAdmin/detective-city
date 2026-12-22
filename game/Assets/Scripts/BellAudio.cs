using UnityEngine;

namespace DetectiveCity
{
    [DisallowMultipleComponent]
    public sealed class BellAudio : MonoBehaviour
    {
        const string MuteKey = "DetectiveCity.ClockmakerStreet.AudioMuted";
        readonly AudioSource[] ambience = new AudioSource[3];
        readonly AudioSource[] impacts = new AudioSource[4];
        readonly AudioClip[] hoofClips = new AudioClip[4];
        readonly double[] lastLanding = { -1, -1, -1, -1 };
        BellStreet street;
        bool muted, awaitingDelivery;
        int nextImpact, hoofPlays;

        internal bool Muted => muted;

        internal static void Attach(BellStreet owner)
        {
            if (!Application.isPlaying || Application.isBatchMode || owner.GetComponent<BellAudio>()) return;
            if (!owner.View.GetComponent<AudioListener>() && !FindFirstObjectByType<AudioListener>())
                owner.View.gameObject.AddComponent<AudioListener>();
            var sound = owner.gameObject.AddComponent<BellAudio>();
            sound.Configure(owner);
        }

        void Configure(BellStreet owner)
        {
            street = owner;
            awaitingDelivery = !BellCarriage.IsSettled(owner);
            muted = PlayerPrefs.GetInt(MuteKey, 0) != 0;
            var rain = LoadRecording("BellRainField");
            var streetNoise = BellAudioClips.Street(owner);
            ambience[0] = Emitter("Rain at the watch shop", new Vector3(2.7f, 2.6f, 1.6f), 5, 26, rain, .25f);
            ambience[1] = Emitter("Rain above the close", new Vector3(-3.5f, 3.5f, 17), 5, 27, rain, .20f);
            ambience[2] = Emitter("Street beyond the bend", new Vector3(.5f, 2.5f, 29), 6, 38, streetNoise, .22f);
            for (int i = 0; i < impacts.Length; i++)
            {
                hoofClips[i] = LoadRecording($"BellHoofStone{i + 1:D2}");
                impacts[i] = Emitter("Delivery hoof", Vector3.zero, 2, 20, null, 0);
            }
            StartAmbience();
        }

        static AudioClip LoadRecording(string name)
        {
            var clip = Resources.Load<AudioClip>(name);
            if (!clip) Debug.LogWarning($"BELL audio recording is missing: {name}.");
            return clip;
        }

        AudioSource Emitter(string label, Vector3 position, float near, float far, AudioClip clip, float volume)
        {
            var emitter = new GameObject(label);
            emitter.transform.SetParent(transform, false);
            emitter.transform.localPosition = BellStreet.Map(position);
            var source = emitter.AddComponent<AudioSource>();
            source.playOnAwake = false;
            source.loop = clip != null;
            source.clip = clip;
            source.volume = volume;
            source.spatialBlend = 1;
            source.dopplerLevel = 0;
            source.rolloffMode = AudioRolloffMode.Linear;
            source.minDistance = near;
            source.maxDistance = far;
            source.mute = muted;
            return source;
        }

        /// <summary>Called by the delivery gait once when a hoof enters committed stance.</summary>
        public static void HoofLanded(BellStreet owner, int hoof, Vector3 position, float strength)
        {
            if (!owner || !owner.TryGetComponent(out BellAudio sound) || !sound.isActiveAndEnabled
                || sound.muted || (uint)hoof >= sound.lastLanding.Length || strength <= 0)
                return;
            double now = AudioSettings.dspTime;
            if (now - sound.lastLanding[hoof] < .08) return;
            sound.lastLanding[hoof] = now;
            int slot = sound.nextImpact;
            sound.nextImpact = (slot + 1) % sound.impacts.Length;
            if (!sound.hoofClips[slot]) return;
            var source = sound.impacts[slot];
            source.Stop();
            source.transform.position = position;
            source.clip = sound.hoofClips[slot];
            source.volume = Mathf.Lerp(.24f, .62f, Mathf.Clamp01(strength));
            source.Play();
            sound.hoofPlays++;
        }

        void Update()
        {
            if (!street || !street.Walker || street.Walker.AutoDrive || !Input.GetKeyDown(KeyCode.M)) return;
            muted = !muted;
            foreach (var source in ambience) source.mute = muted;
            foreach (var source in impacts) source.mute = muted;
            PlayerPrefs.SetInt(MuteKey, muted ? 1 : 0);
            PlayerPrefs.Save();
        }

        void LateUpdate()
        {
            if (!awaitingDelivery || !BellCarriage.IsSettled(street)) return;
            awaitingDelivery = false;
            var listener = street.View.GetComponent<AudioListener>();
            bool cameraListener = listener && listener.isActiveAndEnabled;
            var activeListeners = FindObjectsByType<AudioListener>(FindObjectsSortMode.None);
            int listenerCount = 0;
            foreach (var other in activeListeners) if (other.isActiveAndEnabled) listenerCount++;

            int rainPlaying = (ambience[0].isPlaying ? 1 : 0) + (ambience[1].isPlaying ? 1 : 0);
            float peak = 0;
            var output = new float[256];
            if (listenerCount > 0 && AudioSettings.outputSampleRate > 0)
            {
                AudioListener.GetOutputData(output, 0);
                foreach (float sample in output) peak = Mathf.Max(peak, Mathf.Abs(sample));
            }
            Debug.Log($"BELL audio | cameraListener={cameraListener} activeListeners={listenerCount} "
                + $"rainPlaying={rainPlaying}/2 cityPlaying={ambience[2].isPlaying} hoofPlays={hoofPlays} "
                + $"muted={muted} outputPeak={peak:F5}");
        }

        void OnEnable() => StartAmbience();

        void StartAmbience()
        {
            for (int i = 0; i < ambience.Length; i++)
            {
                var source = ambience[i];
                if (!source || !source.clip || source.isPlaying) continue;
                source.timeSamples = source.clip.samples * i / ambience.Length;
                source.Play();
            }
        }

        void OnDisable()
        {
            foreach (var source in ambience) if (source) source.Stop();
            foreach (var source in impacts) if (source) source.Stop();
        }
    }
}
