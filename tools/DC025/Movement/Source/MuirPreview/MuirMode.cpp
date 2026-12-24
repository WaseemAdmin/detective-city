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
    bTestRun = FParse::Param(Args, TEXT("MuirRunTest"));
    bTest = bTestRun || FParse::Param(Args, TEXT("MuirPassageTest"));
    Player = GetWorld()->GetFirstPlayerController();
    Camera = GetWorld()->SpawnActor<ACameraActor>();
    if (!Player || !Camera || !SpawnDetective())
    {
        UE_LOG(LogTemp, Error, TEXT("DC025 missing player, camera or Detective Muir assets"));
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
    Feet = FVector(-165,-47,0);
    Feet.Z = Ground();
    Pitch = -6.;
    Present(0,0);
    UpdateCamera();
    if (bTest) StartChecks();
    bReady = true;
    UE_LOG(LogTemp, Display, TEXT("DC025 map=%s year=1890 tagged_solids=%d adult_actor=%s"),
           *GetWorld()->GetMapName(), Blockers, *GetNameSafe(Detective));
}

void AMuirMode::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!bReady) return;
    const float Dt = FMath::Min(DeltaSeconds, .10f);
    if (RunTrial >= 0) CheckRun(Dt);
    else if (bTest) CheckRoute(Dt);
    else ReadControls(Dt);
}

void AMuirMode::ReadControls(float Dt)
{
    if (Player->WasInputKeyJustPressed(EKeys::R))
    {
        PendingLook = FVector2D::ZeroVector;
        Heading = BodyYaw;
        Pitch = -6.;
        bInspect = false;
        UpdateCamera(Dt);
        return;
    }
    if (Player->WasInputKeyJustPressed(EKeys::F) && (bInspect || CanInspect()))
        bInspect = !bInspect;
    Look(Dt);
    const bool W = Player->IsInputKeyDown(EKeys::W), S = Player->IsInputKeyDown(EKeys::S);
    const bool A = Player->IsInputKeyDown(EKeys::A), D = Player->IsInputKeyDown(EKeys::D);
    const float Forward = float(W) - float(S);
    const float Side = float(D) - float(A);
    // Explicit cancellation is immediate. Ordinary key release still brakes.
    if (bInspect || (Forward == 0 && Side == 0 && (W || A))) Speed = 0;
    const bool bShift = Player->IsInputKeyDown(EKeys::LeftShift) || Player->IsInputKeyDown(EKeys::RightShift);
    Travel(Dt, bInspect ? 0 : Forward, bInspect ? 0 : Side, !bInspect && Forward > 0 && bShift);
    UpdateCamera(Dt);
}

void AMuirMode::Look(float Dt)
{
    const bool Faster = Player->WasInputKeyJustPressed(EKeys::Equals) || Player->WasInputKeyJustPressed(EKeys::Add);
    const bool Slower = Player->WasInputKeyJustPressed(EKeys::Hyphen) || Player->WasInputKeyJustPressed(EKeys::Subtract);
    if (Faster != Slower)
    {
        Sensitivity = FMath::Clamp(Sensitivity + (Faster ? 2 : -2), 4, 24);
        if (GEngine && !bTest)
            GEngine->AddOnScreenDebugMessage(250,1.4f,FColor::White,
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

void AMuirMode::Travel(float Dt, float WalkAxis, float SideAxis, bool bRun)
{
    const FVector Input(WalkAxis, SideAxis, 0);
    const bool bMoving = !Input.IsZero();
    const double DesiredYaw = Heading + Input.Rotation().Yaw + (WalkAxis < 0 ? 180. : 0.);
    const double Gap = FMath::Abs(FRotator::NormalizeAxis(DesiredYaw - BodyYaw));
    // Include the unconsumed part of this mouse impulse. A high frame rate may
    // otherwise split a reversal into several small turns before we can brake.
    const bool bSprintTurn = Speed > 142. && WalkAxis > 0 &&
        FMath::Abs(FRotator::NormalizeAxis(DesiredYaw + PendingLook.X - WorldDirection.Rotation().Yaw)) > 90.;
    // On a U-turn brake along the old path, then plant until facing the new one.
    bPivoting = bMoving && (bSprintTurn || Gap > 100. || (bPivoting && (Speed > 0 || Gap > 70.)));
    if (bPivoting)
    {
        Speed = FMath::Max(0., Speed - 1420. * Dt);
        if (Speed <= 142.) Face(DesiredYaw, Dt);
    }
    else
    {
        if (bMoving)
        {
            LocalDirection = Input.GetSafeNormal();
            WorldDirection = FRotator(0, Heading, 0).RotateVector(LocalDirection);
        }
        const double WalkSpeed = WalkAxis < 0 ? 93. : 142.;
        const double Target = bRun ? RunSpeed : bMoving ? WalkSpeed : 0.;
        // Do not redirect running momentum into a sideways or backward sprint.
        if (bMoving && WalkAxis <= 0.) Speed = FMath::Min(Speed, WalkSpeed);
        Speed = FMath::FInterpConstantTo(Speed, Target, double(Dt), 670.);
    }
    const FVector Origin = Feet;
    const FVector Waist(0,0,90);
    // The camera is free to orbit while the previous world velocity decays.
    FVector Delta = WorldDirection * Speed * Dt;
    bBlocked = false;
    Obstacle = NAME_None;
    for (int32 Pass = 0; Pass < 2 && !Delta.IsNearlyZero(); ++Pass)
    {
        FHitResult Hit;
        if (!Sweep(Feet+Waist, Feet+Waist+Delta, false, Hit))
        {
            Feet += Delta;
            break;
        }
        bBlocked = true;
        if (Hit.GetActor()) Obstacle = Hit.GetActor()->GetFName();
        Feet += Delta * FMath::Max(0.f, Hit.Time-.001f);
        Delta = FVector::VectorPlaneProject(Delta*(1.-Hit.Time), Hit.Normal);
        Delta.Z = 0;
    }
    Feet.Z = Ground();
    const double Distance = FVector::Dist2D(Feet, Origin);
    if (bBlocked && Distance < .02) Speed = 0;
    if (!bPivoting && Distance >= .001)
    {
        const double TravelYaw = (Feet - Origin).Rotation().Yaw;
        Face(TravelYaw + (LocalDirection.X < 0 ? 180. : 0.), Dt);
    }
    Present(Distance,Dt);
}

double AMuirMode::InteriorBlend() const
{
    return FMath::SmoothStep(440., 545., Feet.Y);
}

double AMuirMode::Ground() const
{
    const double Grade = .04 * Feet.X;
    if (Feet.Y <= 300.) return Grade - .015 * FMath::Abs(Feet.Y);
    if (Feet.Y < 318.) return Grade - .25 * (318. - Feet.Y);
    return FMath::Lerp(Grade, 2., FMath::Clamp((Feet.Y - 440.)/40., 0., 1.));
}

bool AMuirMode::CanInspect() const
{
    return Feet.Y > 642. && FVector::Dist2D(Feet, FVector(405,620,96)) < 185.;
}

void AMuirMode::UpdateCamera(float Dt, bool bMatched)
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
        Eye = FVector(405,640,123);
        Aim = FRotator(-53,-90,0);
    }
    else
    {
        const FVector Pivot = Feet + FVector(0,0,118);
        // Shorten the boom along the look direction before the obstacle sweep.
        // The room's lowest lintel starts at 236 cm. Leave space for the 13 cm
        // probe and near plane, and account for the rise of the street.
        const FVector Forward = Aim.Vector();
        double Arm = FMath::Lerp(303., 239., InteriorBlend());
        if (Forward.Z > 0.) Arm = FMath::Min(Arm, (118.-44.)/Forward.Z);
        if (Forward.Z < 0. && Feet.Y > 180.)
        {
            const double LowRoof = FMath::SmoothStep(180., 330., Feet.Y);
            Arm = FMath::Lerp(Arm,FMath::Min(Arm, (214.-118.)/-Forward.Z),LowRoof);
        }
        // Bring the shoulder in while the boom spans the jambs on either approach.
        const double Across = FMath::SmoothStep(50., 152., FMath::Abs(Feet.X - 50.));
        const double Along = FMath::SmoothStep(285., 360., FMath::Abs(Feet.Y - 515.));
        const double Offset = FMath::Lerp(23.,54.,FMath::Max(Across,Along));
        const FVector Desired = Pivot - Forward*Arm + FRotationMatrix(Aim).GetUnitAxis(EAxis::Y)*Offset;
        FHitResult Hit;
        const FVector ClearEnd = Sweep(Pivot, Desired, true, Hit) ? Hit.Location : Desired;
        SafeBoom = FVector::Dist(Pivot, ClearEnd);
        // Retract on this frame. Recover along the newly swept ray, never across a corner.
        if (Boom < 0. || SafeBoom <= Boom) Boom = SafeBoom;
        else
        {
            const double Gap = SafeBoom - Boom;
            const double Ease = Gap * (1. - FMath::Exp(-12. * Dt));
            Boom += FMath::Min(Ease, FMath::Min(300. * Dt, 10.));
        }
        Eye = SafeBoom > .001 ? Pivot + (ClearEnd - Pivot) * (Boom / SafeBoom) : Pivot;
    }
    if (Detective)
        Detective->SetActorHiddenInGame(bInspect || FVector::Dist2D(Feet, Eye) < 70.);
    Camera->SetActorLocationAndRotation(Eye,Aim);
}
