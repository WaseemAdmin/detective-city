using System;
using System.Collections;
using UnityEngine;
using UnityEngine.Networking;

namespace DetectiveCity
{
    internal sealed class NeighborhoodCaseClient
    {
        private readonly MonoBehaviour owner;
        private UnityWebRequest activeRequest;
        private Coroutine activeCoroutine;

        public CaseView State { get; private set; }
        public string Resolution => State?.resolution;
        public string Error { get; private set; }
        public bool IsWaiting => activeRequest != null;

        public NeighborhoodCaseClient(MonoBehaviour owner)
        {
            this.owner = owner;
        }

        public void Start(Action onSuccess)
        {
            Cancel();
            Send("start", "{}", onSuccess);
        }

        public void Act(CaseAction action, Action onSuccess = null)
        {
            if (State != null)
                Send(State.id, JsonUtility.ToJson(action), onSuccess);
        }

        public void Cancel()
        {
            Error = null;
            if (activeRequest == null)
                return;
            owner.StopCoroutine(activeCoroutine);
            activeRequest.Abort();
            activeRequest.Dispose();
            activeRequest = null;
            activeCoroutine = null;
        }

        private void Send(string route, string json, Action onSuccess = null)
        {
            if (IsWaiting)
                return;
            Error = null;
            string host = string.IsNullOrEmpty(Application.absoluteURL) ? "http://localhost:5181/" : Application.absoluteURL;
            string uri = new Uri(new Uri(host), "/api/watch-case/" + route).AbsoluteUri;
            activeRequest = UnityWebRequest.Post(uri, json, "application/json");
            activeRequest.timeout = 5;
            activeCoroutine = owner.StartCoroutine(Receive(activeRequest, onSuccess));
        }

        private IEnumerator Receive(UnityWebRequest request, Action onSuccess)
        {
            yield return request.SendWebRequest();

            long status = request.responseCode;
            CaseView response = Parse(request);
            request.Dispose();
            activeRequest = null;
            activeCoroutine = null;

            if (status == 404)
            {
                State = null;
                Error = "This session expired. Start the case again to continue.";
            }
            else if (response == null)
            {
                Error = "The case service did not respond. Check the local preview and try again.";
            }
            else
            {
                State = response;
                onSuccess?.Invoke();
            }
        }

        private static CaseView Parse(UnityWebRequest request)
        {
            if (request.result != UnityWebRequest.Result.Success)
                return null;
            try
            {
                CaseView response = JsonUtility.FromJson<CaseView>(request.downloadHandler.text);
                return response?.notebook != null && Guid.TryParse(response.id, out _) ? response : null;
            }
            catch (ArgumentException)
            {
                return null;
            }
        }
    }

    [Serializable]
    internal sealed class CaseAction
    {
        public string kind, subject, topic, mover, reason, place;
    }

    [Serializable]
    internal sealed class CaseView
    {
        public string id = "", title = "", message = "", resolution = "";
        public bool solved = false;
        public NotebookCard[] notebook = Array.Empty<NotebookCard>();
    }

    [Serializable]
    internal sealed class NotebookCard
    {
        public string id = "", title = "", detail = "";
    }
}
