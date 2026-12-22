using Microsoft.Extensions.Caching.Memory;

internal static class WatchCaseEndpoints
{
    public static void MapWatchCase(this WebApplication app)
    {
        var routes = app.MapGroup("/api/watch-case");
        routes.MapPost("/start", (IMemoryCache sessions) => OpenCase(sessions));
        routes.MapPost("/{id:guid}", (Guid id, WatchCaseAction action, IMemoryCache sessions) =>
        {
            if (!sessions.TryGetValue(id, out WatchCaseSession? session) || session == null)
                return Results.NotFound();
            // Rotate the session ID so a delayed action cannot reach the new notebook.
            if (action.Kind == "reset")
            {
                sessions.Remove(id);
                return OpenCase(sessions);
            }
            WatchCaseView? view = session.Apply(action);
            return view == null ? Results.BadRequest() : Results.Ok(view);
        });
    }

    private static IResult OpenCase(IMemoryCache sessions)
    {
        var session = new WatchCaseSession(Guid.NewGuid());
        var opening = session.Opening();
        sessions.Set(opening.Id, session, new MemoryCacheEntryOptions { SlidingExpiration = TimeSpan.FromHours(2) });
        return Results.Ok(opening);
    }
}
