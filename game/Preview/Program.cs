using System.IO.Compression;
using Microsoft.AspNetCore.ResponseCompression;
using Microsoft.AspNetCore.StaticFiles;
using Microsoft.Extensions.FileProviders;

var builder = WebApplication.CreateBuilder(args);
bool neighborhood = builder.Configuration.GetValue<bool>("neighborhood");
builder.WebHost.UseUrls(builder.Configuration["urls"] ?? (neighborhood ? "http://localhost:5181" : "http://localhost:5180"));
builder.Services.AddMemoryCache();
builder.Services.AddResponseCompression(options =>
{
    options.Providers.Add<BrotliCompressionProvider>();
    options.MimeTypes = ResponseCompressionDefaults.MimeTypes
        .Concat(new[] { "application/wasm", "application/octet-stream" });
});
builder.Services.Configure<BrotliCompressionProviderOptions>(options => options.Level = CompressionLevel.Fastest);

var app = builder.Build();
string buildFolder = neighborhood ? "NeighborhoodWeb" : "Web";
string webRoot = Path.GetFullPath(Path.Combine(app.Environment.ContentRootPath, "../Builds", buildFolder));
bool hasBuild = File.Exists(Path.Combine(webRoot, "index.html"));
if (hasBuild)
{
    var files = new PhysicalFileProvider(webRoot);
    var types = new FileExtensionContentTypeProvider();
    types.Mappings[".wasm"] = "application/wasm";
    types.Mappings[".data"] = "application/octet-stream";
    app.UseResponseCompression();
    app.UseDefaultFiles(new DefaultFilesOptions { FileProvider = files });
    app.UseStaticFiles(new StaticFileOptions { FileProvider = files, ContentTypeProvider = types });
}
else
{
    app.MapGet("/", () => Results.Text($"Build the Unity Web player to game/Builds/{buildFolder} first.", statusCode: 503));
}

app.MapPost("/api/prototype/dialogue", (DialogueQuestion request) =>
{
    if (string.IsNullOrWhiteSpace(request.Question) || request.Question.Length > 240)
        return Results.BadRequest();
    if (app.Configuration.GetValue<bool>("simulate-dialogue-failure"))
        return Results.StatusCode(503);

    string line = request.Question.Contains("watch", StringComparison.OrdinalIgnoreCase)
        ? "I can tell you where to start. Check the yellow spill tag beside the watch display."
        : "I was by the exhibit when water started dripping. The yellow spill tag records the time.";
    return Results.Ok(new { line });
});

app.MapWatchCase();
app.Run();

internal sealed record DialogueQuestion(string? Question);
