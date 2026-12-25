#pragma once

#include "CoreMinimal.h"
#include "CollisionQueryParams.h"
#include "GameFramework/GameModeBase.h"
#include "InputCoreTypes.h"
#include "MuirContact.h"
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
    UPROPERTY() TObjectPtr<UAnimSequence> Run;
    UPROPERTY() TObjectPtr<UAnimSequence> Reverse;
    UPROPERTY() TObjectPtr<UAnimSequence> Current;

    FCollisionQueryParams Obstacles;
    FVector Feet = FVector::ZeroVector;
    FVector LocalDirection = FVector::ZeroVector;
    FVector WorldDirection = FVector::ZeroVector;
    FVector2D PendingLook = FVector2D::ZeroVector;
    int32 Sensitivity = 10;
    double BodyYaw = 0;
    static constexpr double RunSpeed = 320.;
    double Boom = -1., SafeBoom = -1.;
    bool bPivoting = false;
    double Heading = 0, Pitch = 0, MeshOffset = 0, Speed = 0, Phase = 0;
    bool bInspect = false, bBlocked = false;
    bool bMotion = false, bWardrobe = false, bMotionReport = false;
    FMuirSoles Soles;
    FString MotionRows;
    int32 MotionFrame = 0;
    double FramePitchOffset = 0.;
    double MotionTime = 0.;
    float MotionDt = 0.f;
    void ConfigureMotion(const TCHAR* Args);
    void RecordMotion();
    bool SaveMotion() const;
    void FrameBoots(FRotator& Aim, const FVector& Eye, float Dt, float HorizontalFov);
    bool bTest = false, bReady = false;
    int32 Blockers = 0;
    bool SpawnDetective();
    void ReadControls(float Dt);
    void Look(float Dt);
    void Face(double TargetYaw, float Dt);
    void Travel(float Dt, float WalkAxis, float SideAxis, bool bRun);
    void Present(double Distance, float Dt);
    void UpdateCamera(float Dt = 0.f, bool bMatched = false);
    bool Sweep(const FVector& Start, const FVector& End, bool bLens, FHitResult& Hit) const;

    double InteriorBlend() const;
    double Ground() const;
    bool CanInspect() const;
    int32 Step = 0, Frames = 0;
    bool bSent = false;
    double Elapsed = 0, RouteTime = 0;
    FKey Held;
    FName Obstacle;
    FName FirstJamb;
    FString Output, Rows;
    void StartChecks();
    void CheckRoute(float Dt);
    void Hold(const FKey& Key);
    bool Reach(bool bX, double Target);
    bool AimAt(double Yaw);
    bool Inspect(bool bExpected);
    void Record(float Dt);
    void Advance(const TCHAR* Photo = nullptr);
    void FinishChecks(bool bPass);
    bool bTestRun = false, bRunPass = true;
    int32 RunTrial = -1, SentKeys = 0, RunShots = 0;
    FString RunRows;
    void CheckRun(float Dt);
    void SendRunKeys(int32 Keys);
    void RecordRun(float Dt, const TCHAR* Label, int32 Down);
};
