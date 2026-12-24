#pragma once

#include "CoreMinimal.h"
#include "CollisionQueryParams.h"
#include "GameFramework/GameModeBase.h"
#include "MuirMode.generated.h"

class ACameraActor;
class UAnimSequence;
class USkeletalMeshComponent;

UCLASS()
class AMuirMode : public AGameModeBase
{
    GENERATED_BODY()

public:
    AMuirMode();
    void BeginPlay() override;
    void Tick(float DeltaSeconds) override;

private:
    UPROPERTY() TObjectPtr<ACameraActor> Camera;
    UPROPERTY() TObjectPtr<APlayerController> Player;
    UPROPERTY() TObjectPtr<AActor> Detective;
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> Body;
    UPROPERTY() TObjectPtr<UAnimSequence> Idle;
    UPROPERTY() TObjectPtr<UAnimSequence> Walk;
    UPROPERTY() TObjectPtr<UAnimSequence> Reverse;
    UPROPERTY() TObjectPtr<UAnimSequence> Current;

    FCollisionQueryParams Obstacles;
    FVector Feet = FVector::ZeroVector;
    FVector LocalDirection = FVector::ZeroVector;
    FVector2D PendingLook = FVector2D::ZeroVector;
    int32 Sensitivity = 10;
    double BodyYaw = 0;
    bool bPivoting = false;
    double Heading = 0, Pitch = 0, MeshOffset = 0, Speed = 0, Phase = 0;
    bool bAdult = false, bIndoor = true, bInspect = false, bBlocked = false;
    bool bTest = false, bReady = false;
    int32 Blockers = 0;
    bool SpawnDetective();
    void Enter(bool bWorkshop);
    void ReadControls(float Dt);
    void Look(float Dt);
    void Face(double TargetYaw, float Dt);
    void Travel(float Dt, float WalkAxis, float TurnDegrees, float SideAxis = 0);
    void Present(double Distance, float Dt);
    void UpdateCamera(bool bMatched = false);
    bool Sweep(const FVector& Start, const FVector& End, bool bLens, FHitResult& Hit) const;

    int32 Step = 0;
    double Elapsed = 0, DistanceWalked = 0, StopDrift = 0, LegExcursion = 0;
    bool bStreetHit = false, bRoomHit = false, bTurned = false;
    bool bClearance = false, bFarRejected = false, bOpened = false, bClosed = false;
    bool bSentF = false, bReadF = false, bResumed = false;
    double InspectY = 0;
    void CheckPitch();
    void CheckF(float Dt);
    FString Output, Rows;
    FVector FirstFoot = FVector::ZeroVector;
    void StartChecks();
    void CheckRoute(float Dt);
    bool bControlsTest = false, bControlsOK = true;
    int32 Trial = 0;
    double TrialTime = 0, StartYaw = 0, StartPitch = 0, Peak = 0;
    FVector StartFeet = FVector::ZeroVector;
    FString InputRows;
    int32 LateralFrame = 0;
    void RecordInput(const TCHAR* Name, float Dt);
    int32 SequenceStep = 0;
    double SequenceTime = 0, ForwardPhase = 0;
    bool bBraked = false;
    bool CheckReversals(float Dt);
    void CheckControls(float Dt);
    void Advance(const TCHAR* Photo = nullptr);
    void FinishChecks();
};
