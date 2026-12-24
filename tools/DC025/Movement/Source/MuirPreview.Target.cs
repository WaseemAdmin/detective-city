using UnrealBuildTool;

public class MuirPreviewTarget : TargetRules
{
    public MuirPreviewTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        ExtraModuleNames.Add("MuirPreview");
    }
}
