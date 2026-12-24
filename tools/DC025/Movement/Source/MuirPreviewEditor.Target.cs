using UnrealBuildTool;

public class MuirPreviewEditorTarget : TargetRules
{
    public MuirPreviewEditorTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        ExtraModuleNames.Add("MuirPreview");
    }
}
