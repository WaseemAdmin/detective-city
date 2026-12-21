using Microsoft.Extensions.Caching.Memory;

internal static class WatchCaseEndpoints
{
    public static void MapWatchCase(this WebApplication app)
    {
        var routes = app.MapGroup("/api/watch-case");
        routes.MapPost("/start", (IMemoryCache sessions) =>
        {
            var id = Guid.NewGuid();
            var session = new WatchCaseSession(id);
            sessions.Set(id, session, new MemoryCacheEntryOptions { SlidingExpiration = TimeSpan.FromHours(2) });
            return Results.Ok(session.Opening());
        });

        routes.MapPost("/{id:guid}", (Guid id, WatchCaseAction action, IMemoryCache sessions) =>
        {
            if (!sessions.TryGetValue(id, out WatchCaseSession? session) || session == null)
                return Results.NotFound();
            WatchCaseView? view = session.Apply(action);
            return view == null ? Results.BadRequest() : Results.Ok(view);
        });
    }
}
