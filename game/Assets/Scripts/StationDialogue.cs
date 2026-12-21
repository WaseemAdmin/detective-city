using System;
using System.Collections;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;

namespace DetectiveCity
{
    internal sealed class StationDialogue
    {
        private const string FallbackReply = "I saw water reach the exhibit. Check the yellow spill tag by the display.";

        private readonly MonoBehaviour coroutineOwner;
        private UnityWebRequest activeRequest;
        private Coroutine activeCoroutine;

        public bool IsWaiting => activeRequest != null;
        public string Reply { get; private set; } = "";

        public StationDialogue(MonoBehaviour coroutineOwner)
        {
            this.coroutineOwner = coroutineOwner;
        }

        public bool TryAsk(string question)
        {
            string message = question.Trim();
            if (IsWaiting || message.Length == 0)
                return false;

            Reply = "";
            activeRequest = CreateRequest(message);
            activeCoroutine = coroutineOwner.StartCoroutine(FetchReply(activeRequest));
            return true;
        }

        public void Reset()
        {
            Reply = "";
            if (activeRequest == null)
                return;

            UnityWebRequest request = activeRequest;
            activeRequest = null;
            coroutineOwner.StopCoroutine(activeCoroutine);
            activeCoroutine = null;
            request.Abort();
            request.Dispose();
        }

        private static UnityWebRequest CreateRequest(string message)
        {
            string host = string.IsNullOrEmpty(Application.absoluteURL)
                ? "http://localhost:5180/"
                : Application.absoluteURL;
            string endpoint = new Uri(new Uri(host), "/api/prototype/dialogue").AbsoluteUri;
            string payload = JsonUtility.ToJson(new DialogueQuestion { question = message });
            var request = new UnityWebRequest(endpoint, UnityWebRequest.kHttpVerbPOST)
            {
                uploadHandler = new UploadHandlerRaw(Encoding.UTF8.GetBytes(payload)),
                downloadHandler = new DownloadHandlerBuffer(),
                timeout = 4
            };
            request.SetRequestHeader("Content-Type", "application/json");
            return request;
        }

        private IEnumerator FetchReply(UnityWebRequest request)
        {
            yield return request.SendWebRequest();
            if (activeRequest != request)
                yield break;

            try
            {
                Reply = ReadReply(request);
            }
            finally
            {
                activeRequest = null;
                activeCoroutine = null;
                request.Dispose();
            }
        }

        private static string ReadReply(UnityWebRequest request)
        {
            if (request.result != UnityWebRequest.Result.Success)
                return FallbackReply;

            try
            {
                var response = JsonUtility.FromJson<DialogueReply>(request.downloadHandler.text);
                return string.IsNullOrWhiteSpace(response?.line) ? FallbackReply : response.line;
            }
            catch (ArgumentException)
            {
                return FallbackReply;
            }
        }

        [Serializable]
        private sealed class DialogueQuestion
        {
            public string question;
        }

        [Serializable]
        private sealed class DialogueReply
        {
            public string line = "";
        }
    }
}
