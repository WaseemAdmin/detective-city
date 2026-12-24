#include "MuirMode.h"
#include "Animation/AnimSequence.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"

namespace
{
UAnimSequence* Sequence(const TCHAR* Name)
{
    const FString Root = TEXT("/MetaHumanCharacter/Optional/Animation/UEFNAnimPreset/Locomotion/");
    return LoadObject<UAnimSequence>(nullptr, *(Root + Name + TEXT(".") + Name));
}
}

bool AMuirMode::SpawnDetective()
{
    UClass* Fit = LoadClass<AActor>(nullptr, TEXT("/Game/DC023WearFit/BP_DanielFit.BP_DanielFit_C"));
    Idle = Sequence(TEXT("AS_MH_Neutral_Stand_Idle_Loop"));
    Walk = Sequence(TEXT("AS_MH_Neutral_Walk_Loop_F"));
    Reverse = Sequence(TEXT("AS_MH_Neutral_Walk_Loop_B"));
    Left = Sequence(TEXT("AS_MH_Neutral_Walk_Loop_LR"));
    Right = Sequence(TEXT("AS_MH_Neutral_Walk_Loop_RL"));
    if (!Fit || !Idle || !Walk || !Reverse || !Left || !Right) return false;
    Detective = GetWorld()->SpawnActor<AActor>(Fit, FVector::ZeroVector, FRotator::ZeroRotator);
    if (!Detective) return false;
    Detective->SetActorEnableCollision(false);
    Detective->GetRootComponent()->SetMobility(EComponentMobility::Movable);
    USkeletalMeshComponent* Clothing = nullptr;
    TInlineComponentArray<USkeletalMeshComponent*> Parts(Detective);
    for (auto* Part : Parts)
    {
        if (Part->GetFName() == TEXT("Body")) Body = Part;
        if (Part->GetFName() == TEXT("SkeletalMesh")) Clothing = Part;
    }
    if (!Body || !Clothing || !Body->DoesSocketExist(TEXT("foot_l"))) return false;
    Body->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    Clothing->SetLeaderPoseComponent(Body);
    MeshOffset = -90. - Body->GetComponentRotation().Yaw;
    UE_LOG(LogTemp, Display, TEXT("DC024 Detective Muir class=%s body=%s clothing=%s offset=%.1f walk=%.3fs"),
        *Fit->GetPathName(), *Body->GetName(), *Clothing->GetName(), MeshOffset, Walk->GetPlayLength());
    return true;
}

void AMuirMode::Present(double Distance)
{
    if (!bAdult) return;
    // Keep the frame-zero sole correction from the two verified DC023 levels.
    const double Lift = bIndoor ? 2.85 : 3.465;
    Detective->SetActorLocationAndRotation(Feet + FVector(0,0,Lift), FRotator(0,Heading+MeshOffset,0));
    UAnimSequence* Clip = Idle.Get();
    if (Distance >= .001)
    {
        if (LocalDirection.X == 0.) Clip = LocalDirection.Y < 0 ? Left.Get() : Right.Get();
        else Clip = LocalDirection.X < 0 ? Reverse.Get() : Walk.Get();
    }
    if (Clip != Current)
    {
        Current = Clip;
        Phase = 0;
        Body->PlayAnimation(Clip, true);
        Body->SetPlayRate(0.f);
    }
    // Travel after the sweep drives gait. A blocked step cannot advance the loop.
    if (Clip != Idle)
        Phase = FMath::Fmod(Phase + Distance / (Clip == Reverse ? 93. : 142.), double(Clip->GetPlayLength()));
    Body->SetPosition(float(Phase), false);
}
