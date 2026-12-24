#include "MuirMode.h"
#include "MuirGait.h"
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
    Run = Sequence(TEXT("AS_MH_Neutral_Run_Loop_F"));
    Reverse = Sequence(TEXT("AS_MH_Neutral_Walk_Loop_B"));
    if (!Fit || !Idle || !Walk || !Run || !Reverse) return false;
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
    Body->SetAnimInstanceClass(UMuirGait::StaticClass());
    if (!Cast<UMuirGait>(Body->GetAnimInstance())) return false;
    Clothing->SetLeaderPoseComponent(Body);
    MeshOffset = -90. - Body->GetComponentRotation().Yaw;
    UE_LOG(LogTemp, Display, TEXT("DC025 Detective Muir class=%s body=%s clothing=%s offset=%.1f walk=%.3fs"),
        *Fit->GetPathName(), *Body->GetName(), *Clothing->GetName(), MeshOffset, Walk->GetPlayLength());
    return true;
}

void AMuirMode::Present(double Distance, float Dt)
{
    // Keep the frame-zero sole correction from the two verified DC023 levels.
    const double Lift = FMath::Lerp(3.465, 2.85, InteriorBlend());
    Detective->SetActorLocationAndRotation(Feet + FVector(0,0,Lift), FRotator(0,BodyYaw+MeshOffset,0));
    UAnimSequence* Clip = Idle.Get();
    if (Distance >= .001)
    {
        const bool bRunning = LocalDirection.X > 0 && Speed > (142. + RunSpeed) * .5;
        Clip = LocalDirection.X < 0 ? Reverse.Get() : bRunning ? Run.Get() : Walk.Get();
    }
    Current = Clip;
    // Travel after the sweep drives gait. A blocked step cannot advance the loop.
    const double Cadence = Clip == Run ? RunSpeed : Clip == Reverse ? 93. : 142.;
    const double AdvanceTime = Clip == Idle ? 0. : Distance / Cadence;
    Phase = CastChecked<UMuirGait>(Body->GetAnimInstance())->Drive(Clip, AdvanceTime, Dt);
}
