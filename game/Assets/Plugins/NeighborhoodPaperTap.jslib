mergeInto(LibraryManager.library, {
    NeighborhoodPaperTap: function () {
        try {
            var Audio = window.AudioContext || window.webkitAudioContext;
            if (!Audio) return;
            var context = Module.dcPaperAudio || (Module.dcPaperAudio = new Audio());
            if (context.state === 'suspended') context.resume().catch(function () {});
            var buffer = context.createBuffer(1, Math.floor(context.sampleRate * 0.1), context.sampleRate);
            var samples = buffer.getChannelData(0);
            for (var i = 0; i < samples.length; i++) {
                samples[i] = (Math.random() * 2 - 1) * 0.065 * Math.exp(-6 * i / samples.length);
            }
            var source = context.createBufferSource();
            source.buffer = buffer;
            source.connect(context.destination);
            source.start();
        } catch (error) {
            // Evidence feedback remains visible when browser audio is unavailable.
        }
    }
});
