using UnrealBuildTool;

public class MuirPreview : ModuleRules
{
    public MuirPreview(ReadOnlyTargetRules target) : base(target)
    {
        PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore", "PhysicsCore" });
        PrivateDependencyModuleNames.AddRange(new[] { "AnimationCore", "Json" });
    }
}
