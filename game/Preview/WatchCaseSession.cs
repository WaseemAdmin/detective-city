internal sealed class WatchCaseSession(Guid id)
{
    private static readonly EvidenceCard Spill = new("spill", "Spill 07",
        "19:04. Active drip over the pocket-watch display.");
    private static readonly EvidenceCard Transfer = new("transfer", "Transfer slip",
        "19:06. Pocket watch transferred to the Station Office by the caretaker. Reference: Spill 07.");
    private static readonly EvidenceCard Sighting = new("sighting", "Café sighting",
        "At 19:03 I saw the caretaker head to the entrance with a green box. At 19:06 they carried a gray tray toward the office. I couldn't see what was in the tray.");
    private static readonly EvidenceCard Account = new("account", "Caretaker's account",
        "The green box was empty. When the display started dripping, I carried the watch to my office in the gray padded tray.");
    private static readonly EvidenceCard Watch = new("watch", "Recovered watch",
        "The swallow engraving matches the incident card. This is the missing watch, recovered in the station office.");

    private readonly Dictionary<string, EvidenceCard> notebook = new();
    private bool solved;

    public WatchCaseView Opening() => View("Missing pocket watch",
        "Last seen at 19:00. Look for a swallow engraving. Establish who moved the watch, why, and where it went.");

    public WatchCaseView? Apply(WatchCaseAction action)
    {
        lock (notebook)
        {
            return action.Kind switch
            {
                "inspect" => Inspect(action.Subject),
                "question" => Question(action.Subject, action.Topic),
                "submit" => Submit(action.Mover, action.Reason, action.Place),
                "reset" => Reset(),
                _ => null
            };
        }
    }

    private WatchCaseView? Inspect(string? subject) => subject switch
    {
        "spill" => Record(Spill),
        "transfer" => Record(Transfer),
        "watch" => Record(Watch),
        _ => null
    };

    private WatchCaseView? Question(string? witness, string? topic) => (witness, topic) switch
    {
        ("attendant", "watch") => View("Exhibit attendant",
            "I checked it at 19:00. I put a tag beside the drip, then left for a cloth. The café owner could see both doors from the doorway."),
        ("cafe-owner", "sighting") => Record(Sighting),
        ("caretaker", "watch") => Record(Account),
        ("caretaker", "show-sighting") when notebook.ContainsKey(Sighting.Id) => Record(Account),
        ("caretaker", "show-sighting") => View("Station caretaker", "Ask the café owner what they saw first."),
        _ => null
    };

    private WatchCaseView? Submit(string? mover, string? reason, string? place)
    {
        if (mover is not ("caretaker" or "attendant" or "cafe-owner")
            || reason is not ("leak" or "theft" or "unknown")
            || place is not ("office" or "cafe" or "exit"))
            return null;

        if (solved)
            return SolvedView();
        if (!notebook.ContainsKey(Watch.Id))
            return View("Location still open", "Recover the watch and match its swallow engraving.");
        if (place != "office")
            return View("Check the location", "Review where you found the watch with the matching engraving.");

        bool physicalProof = notebook.ContainsKey(Spill.Id) && notebook.ContainsKey(Transfer.Id);
        bool witnessProof = notebook.ContainsKey(Sighting.Id) && notebook.ContainsKey(Account.Id);
        if (!physicalProof && !witnessProof)
        {
            if (notebook.ContainsKey(Transfer.Id))
                return View("Reason still open", "Trace the transfer slip's reference to Spill 07 in the exhibition hall.");
            if (notebook.ContainsKey(Sighting.Id))
                return View("Reason still open", "Ask the caretaker which of the two trips involved the watch.");
            return View("Mover and reason still open",
                "Compare the exhibition tag and office records, or speak with the café owner and caretaker.");
        }
        if (mover != "caretaker")
            return View("Check the mover", "Review who carried the tray to the office.");
        if (reason != "leak")
            return View("Check the reason", "Review what happened at the display before the transfer.");

        solved = true;
        return SolvedView();
    }

    private WatchCaseView SolvedView() => View("Case solved",
        "The caretaker moved the watch to the station office to protect it from the leak.");

    private WatchCaseView Reset()
    {
        notebook.Clear();
        solved = false;
        return Opening();
    }

    private WatchCaseView Record(EvidenceCard card)
    {
        notebook.TryAdd(card.Id, card);
        return View(card.Title, card.Detail);
    }

    private WatchCaseView View(string title, string message) =>
        new(id, title, message, solved, notebook.Values.ToArray());
}

internal sealed record WatchCaseAction(string? Kind, string? Subject, string? Topic,
    string? Mover, string? Reason, string? Place);
internal sealed record EvidenceCard(string Id, string Title, string Detail);
internal sealed record WatchCaseView(Guid Id, string Title, string Message, bool Solved, EvidenceCard[] Notebook);
