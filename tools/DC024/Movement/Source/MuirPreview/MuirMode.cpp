#include "MuirMode.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerInput.h"
#include "InputCoreTypes.h"
#include "Misc/CommandLine.h"

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, MuirPreview, "MuirPreview");

AMuirMode::AMuirMode()
{
    DefaultPawnClass = nullptr;
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.bStartWithTickEnabled = true;
}

void AMuirMode::BeginPlay()
{
    Super::BeginPlay();
    const TCHAR* Args = FCommandLine::Get();
    bAdult = FParse::Param(Args, TEXT("Muir1890"));
    bControlsTest = bAdult && FParse::Param(Args, TEXT("MuirControlsTest"));
    bTest = bControlsTest || (bAdult && FParse::Param(Args, TEXT("MuirTest")));
    Player = GetWorld()->GetFirstPlayerController();
    Camera = GetWorld()->SpawnActor<ACameraActor>();
    if (!Player || !Camera || (bAdult && !SpawnDetective()))
    {
        UE_LOG(LogTemp, Error, TEXT("DC024 missing player, camera or Detective Muir assets"));
        if (bTest) FPlatformMisc::RequestExit(false);
        return;
    }

    // Exclude the inherited merged scenery and VFX. Only authored proxy solids block traversal.
    for (TActorIterator<AActor> It(GetWorld()); It; ++It)
    {
        if (It->ActorHasTag(TEXT("MuirBlock"))) ++Blockers;
        else Obstacles.AddIgnoredActor(*It);
    }
    Player->bAutoManageActiveCameraTarget = false;
    Player->SetInputMode(FInputModeGameOnly());
    Player->SetShowMouseCursor(false);
    Player->SetViewTarget(Camera);
    auto* Lens = Camera->GetCameraComponent();
    auto& Post = Lens->PostProcessSettings;
    Post.bOverride_AutoExposureMethod = true;
    Post.AutoExposureMethod = AEM_Manual;
    Post.bOverride_AutoExposureApplyPhysicalCameraExposure = true;
    Post.AutoExposureApplyPhysicalCameraExposure = false;
    Post.bOverride_AutoExposureBias = true;
    Post.AutoExposureBias = -10;
    Enter(!bAdult || (!bTest && FParse::Param(Args, TEXT("MuirWorkshop"))));
    if (bTest) StartChecks();
    bReady = true;
    UE_LOG(LogTemp, Display, TEXT("DC024 map=%s year=%d tagged_solids=%d adult_actor=%s"),
           *GetWorld()->GetMapName(), bAdult ? 1890 : 1880, Blockers, *GetNameSafe(Detective));
}

void AMuirMode::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!bReady) return;
    const float Dt = FMath::Min(DeltaSeconds, .10f);
    if (bTest) CheckRoute(Dt);
    else ReadControls(Dt);
}

void AMuirMode::Enter(bool bWorkshop)
{
    bIndoor = bWorkshop;
    Feet = bIndoor ? FVector(0,3020,0) : FVector(-165,-47,-7.305);
    Heading = bIndoor ? -90. : 0.;
    BodyYaw = Heading;
    PendingLook = FVector2D::ZeroVector;
    Pitch = bAdult ? -6. : -10.;
    Phase = Speed = 0;
    LocalDirection = FVector::ZeroVector;
    bInspect = bBlocked = bPivoting = false;
    Present(0,0);
    UpdateCamera();
}

void AMuirMode::ReadControls(float Dt)
{
    const bool bSwitch = bAdult && Player->WasInputKeyJustPressed(EKeys::Tab);
    if (bSwitch || Player->WasInputKeyJustPressed(EKeys::R))
    {
        Enter(bSwitch ? !bIndoor : bIndoor);
        return;
    }
    if (bIndoor && Player->WasInputKeyJustPressed(EKeys::F) &&
        FVector::Dist2D(Feet, FVector(185,2580,0)) < 185.)
        bInspect = !bInspect;
    Look(Dt);
    const bool W = Player->IsInputKeyDown(EKeys::W), S = Player->IsInputKeyDown(EKeys::S);
    const bool A = Player->IsInputKeyDown(EKeys::A), D = Player->IsInputKeyDown(EKeys::D);
    const float Forward = float(W) - float(S);
    const float Side = float(D) - float(A);
    // Explicit cancellation is immediate. Ordinary key release still brakes.
    if (bInspect || (Forward == 0 && Side == 0 && (W || A))) Speed = 0;
    Travel(Dt, bInspect ? 0 : Forward, 0, bInspect ? 0 : Side);
    UpdateCamera();
}

void AMuirMode::Look(float Dt)
{
    const bool Faster = Player->WasInputKeyJustPressed(EKeys::Equals) || Player->WasInputKeyJustPressed(EKeys::Add);
    const bool Slower = Player->WasInputKeyJustPressed(EKeys::Hyphen) || Player->WasInputKeyJustPressed(EKeys::Subtract);
    if (Faster != Slower)
    {
        Sensitivity = FMath::Clamp(Sensitivity + (Faster ? 2 : -2), 4, 24);
        if (GEngine && !bTest)
            GEngine->AddOnScreenDebugMessage(240,1.4f,FColor::White,
                FString::Printf(TEXT("Mouse sensitivity %d%%"), Sensitivity * 10));
    }
    if (bInspect || !Player->PlayerInput)
    {
        PendingLook = FVector2D::ZeroVector;
        return;
    }
    // Mouse counts already integrate over the frame. Only the smoothing uses time.
    const FVector2D Counts(Player->PlayerInput->GetRawKeyValue(EKeys::MouseX),
        Player->PlayerInput->GetRawKeyValue(EKeys::MouseY));
    PendingLook += Counts * (.01 * Sensitivity);
    PendingLook.Y = FMath::Clamp(PendingLook.Y, -64. - Pitch, 43. - Pitch);
    const FVector2D Applied = PendingLook * (1. - FMath::Exp(-double(Dt)/.012));
    PendingLook -= Applied;
    Heading = FRotator::NormalizeAxis(Heading + Applied.X);
    Pitch += Applied.Y;
}

bool AMuirMode::Sweep(const FVector& Start, const FVector& End, bool bLens, FHitResult& Hit) const
{
    const auto Shape = bLens ? FCollisionShape::MakeSphere(13.f) : FCollisionShape::MakeCapsule(34.f,84.f);
    return GetWorld()->SweepSingleByChannel(Hit, Start, End, FQuat::Identity, ECC_Pawn, Shape, Obstacles);
}

void AMuirMode::Face(double TargetYaw, float Dt)
{
    const double Error = FRotator::NormalizeAxis(TargetYaw - BodyYaw);
    const double Limit = 640. * Dt;
    const double Turn = FMath::Clamp(Error * (1. - FMath::Exp(-18. * Dt)), -Limit, Limit);
    BodyYaw = FRotator::NormalizeAxis(BodyYaw + Turn);
}

void AMuirMode::Travel(float Dt, float WalkAxis, float TurnDegrees, float SideAxis)
{
    Heading = FRotator::NormalizeAxis(Heading + TurnDegrees);
    const FVector Input(WalkAxis, SideAxis, 0);
    const bool bMoving = !Input.IsZero();
    const double DesiredYaw = Heading + Input.Rotation().Yaw + (WalkAxis < 0 ? 180. : 0.);
    const double Gap = FMath::Abs(FRotator::NormalizeAxis(DesiredYaw - BodyYaw));
    // On a U-turn brake along the old path, then plant until facing the new one.
    bPivoting = bMoving && (Gap > 100. || (bPivoting && (Speed > 0 || Gap > 70.)));
    if (bPivoting)
    {
        Face(DesiredYaw, Dt);
        Speed = FMath::Max(0., Speed - 1420. * Dt);
    }
    else
    {
        if (bMoving) LocalDirection = Input.GetSafeNormal();
        const double Target = bMoving ? (WalkAxis < 0 ? 93. : 142.) : 0.;
        Speed = FMath::FInterpConstantTo(Speed, Target, double(Dt), 670.);
    }
    const FVector Origin = Feet;
    const FVector Waist(0,0,90);
    FVector Delta = FRotator(0, Heading, 0).RotateVector(LocalDirection) * Speed * Dt;
    bBlocked = false;
    for (int32 Pass = 0; Pass < 2 && !Delta.IsNearlyZero(); ++Pass)
    {
        FHitResult Hit;
        if (!Sweep(Feet+Waist, Feet+Waist+Delta, false, Hit))
        {
            Feet += Delta;
            break;
        }
        bBlocked = true;
        Feet += Delta * FMath::Max(0.f, Hit.Time-.001f);
        Delta = FVector::VectorPlaneProject(Delta*(1.-Hit.Time), Hit.Normal);
        Delta.Z = 0;
    }
    Feet.Z = bIndoor ? 0. : .04*Feet.X-.015*FMath::Abs(Feet.Y);
    const double Distance = FVector::Dist2D(Feet, Origin);
    if (bBlocked && Distance < .02) Speed = 0;
    if (!bPivoting && Distance >= .001)
    {
        const double TravelYaw = (Feet - Origin).Rotation().Yaw;
        const double Facing = TravelYaw + (LocalDirection.X < 0 ? 180. : 0.);
        const double Error = FRotator::NormalizeAxis(Facing - BodyYaw);
        const double Limit = 640. * Dt;
        const double Turn = FMath::Clamp(Error * (1. - FMath::Exp(-18. * Dt)), -Limit, Limit);
        BodyYaw = FRotator::NormalizeAxis(BodyYaw + Turn);
    }
    Present(Distance,Dt);
}

void AMuirMode::UpdateCamera(bool bMatched)
{
    auto* Lens = Camera->GetCameraComponent();
    Lens->SetFieldOfView(bInspect ? 28.f : 84.342018f);
    FRotator Aim(Pitch,Heading,0);
    FVector Eye = Feet + FVector(0,0,146);
    if (bMatched)
    {
        Eye = FVector(-465,85,113);
        Aim = FRotator(-1.5,0,0);
    }
    else if (bInspect)
    {
        Eye = FVector(185,2600,121);
        Aim = FRotator(-53,-90,0);
    }
    else if (bAdult)
    {
        const FVector Pivot = Feet + FVector(0,0,118);
        // Shorten the boom along the look direction before the obstacle sweep.
        // The room's lowest lintel starts at 236 cm. Leave space for the 13 cm
        // probe and near plane, and account for the rise of the street.
        const FVector Forward = Aim.Vector();
        double Arm = bIndoor ? 239. : 303.;
        if (Forward.Z > 0.) Arm = FMath::Min(Arm, (118.-44.)/Forward.Z);
        if (bIndoor && Forward.Z < 0.) Arm = FMath::Min(Arm, (214.-118.)/-Forward.Z);
        const FVector Desired = Pivot - Forward*Arm + FRotationMatrix(Aim).GetUnitAxis(EAxis::Y)*54.;
        FHitResult Hit;
        Eye = Sweep(Pivot, Desired, true, Hit) ? Hit.Location : Desired;
    }
    if (Detective)
        Detective->SetActorHiddenInGame(bInspect || FVector::Dist2D(Feet, Eye) < 70.);
    Camera->SetActorLocationAndRotation(Eye,Aim);
}
