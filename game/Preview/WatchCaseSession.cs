internal sealed class WatchCaseSession(Guid id)
{
    private static readonly EvidenceCard Spill = new("spill", "Spill 07",
        "19:04  •  Attendant tagged a drip over the exhibition stand.");
    private static readonly EvidenceCard Transfer = new("transfer", "Transfer slip",
        "19:06  •  Pocket watch taken to the station office on a gray tray. Carried by the caretaker. Reference: Spill 07.");
    private static readonly EvidenceCard Sighting = new("sighting", "Café sighting",
        "19:03  •  Green box toward the exit. 19:06  •  Gray tray toward the office. The café owner could not see inside.");
    private static readonly EvidenceCard Account = new("account", "Caretaker's account",
        "The green box was empty. At 19:06 I carried the watch to my office in the gray padded tray to protect it from the leak over the stand. I should've told the attendant.");
    private static readonly EvidenceCard Watch = new("watch", "Recovered watch",
        "The swallow engraving matches the incident card. This is the missing watch, recovered in the station office.");

    private readonly Dictionary<string, EvidenceCard> notebook = new();
    private string? resolution;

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
                _ => null
            };
        }
    }

    private WatchCaseView? Inspect(string? subject) => subject switch
    {
        "spill" => Record(Spill),
        "transfer" => Record(Transfer),
        "watch" => Record(Watch, "The swallow engraving matches. Location confirmed: station office. " +
            (HasProof ? "Review your findings in Deduction." : "How did it get here? Check the hall records or ask at the café.")),
        _ => null
    };

    private WatchCaseView? Question(string? witness, string? topic) => (witness, topic) switch
    {
        ("attendant", "watch") => View("Exhibit attendant",
            "I promised the family I’d hand it back myself. It was here at seven. I left for a cloth after tagging the drip. Ask at the café. You can see both doors from there."),
        ("cafe-owner", "sighting") => Record(Sighting, notebook.ContainsKey(Sighting.Id)
            ? "See how high that counter is? I couldn't see into the tray. The green box went out first, then the gray tray went toward the office."
            : "At 19:03 the caretaker carried a green box toward the exit. At 19:06 I saw a gray tray heading toward the office. All I could see was the rim."),
        ("caretaker", "watch") when notebook.ContainsKey(Account.Id) => View("Station caretaker", Account.Detail),
        ("caretaker", "watch") => View("Station caretaker", notebook.ContainsKey(Sighting.Id)
            ? "You spoke to the café owner? Show me what they saw and I’ll explain."
            : "I made two trips. The café owner could see the walkway. Ask which way I went each time."),
        ("caretaker", "show-sighting") when notebook.ContainsKey(Sighting.Id) => Record(Account),
        ("caretaker", "show-sighting") => View("Station caretaker", "Ask the café owner what they saw first."),
        _ => null
    };

    private bool HasRecords => notebook.ContainsKey(Spill.Id) && notebook.ContainsKey(Transfer.Id);
    private bool HasProof => HasRecords || (notebook.ContainsKey(Sighting.Id) && notebook.ContainsKey(Account.Id));

    private WatchCaseView? Submit(string? mover, string? reason, string? place)
    {
        if (mover is not ("caretaker" or "attendant" or "cafe-owner")
            || reason is not ("leak" or "theft" or "unknown")
            || place is not ("office" or "cafe" or "exit"))
            return null;

        if (resolution != null)
            return View("Case solved", resolution);
        if (!notebook.ContainsKey(Watch.Id))
            return View("Location still open", "Recover the watch and match its swallow engraving.");
        if (place != "office")
            return View("Check the location", "Review where you found the watch with the matching engraving.");

        if (!HasProof)
        {
            if (notebook.ContainsKey(Transfer.Id))
                return View("Reason still open", "Trace the transfer slip's reference to Spill 07 in the exhibition hall.");
            if (notebook.ContainsKey(Sighting.Id))
                return View("Reason still open", "Ask the caretaker which of the two trips involved the watch.");
            if (notebook.ContainsKey(Spill.Id))
                return View("Mover still open", "Look for an office record referencing Spill 07.");
            return View("Mover and reason still open",
                "Compare the exhibition tag and office records, or speak with the café owner and caretaker.");
        }
        if (mover != "caretaker")
            return View("Check the mover", "Check the slip or show the café sighting to the caretaker.");
        if (reason != "leak")
            return View("Check the reason", "Review what happened at the display before the transfer.");

        string proof = HasRecords ? "The tag and slip match." : "The two accounts agree.";
        resolution = proof + " The caretaker took the watch to the office to keep it dry.\n" +
            "Attendant: “There’s the swallow. Now I can tell the family their watch is safe.”";
        return View("Case solved", resolution);
    }

    private WatchCaseView Record(EvidenceCard card, string? reply = null)
    {
        notebook.TryAdd(card.Id, card);
        return View(card.Title, reply ?? card.Detail);
    }

    private WatchCaseView View(string title, string message) =>
        new(id, title, message, resolution != null, notebook.Values.ToArray(), resolution);
}

internal sealed record WatchCaseAction(string? Kind, string? Subject, string? Topic,
    string? Mover, string? Reason, string? Place);
internal sealed record EvidenceCard(string Id, string Title, string Detail);
internal sealed record WatchCaseView(Guid Id, string Title, string Message, bool Solved, EvidenceCard[] Notebook, string? Resolution);
