#include "MuirMode.h"
#include "Animation/AnimSequence.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "UnrealClient.h"

namespace
{
double ViewAspect(const UWorld* World)
{
    const UGameViewportClient* Viewport = World->GetGameViewport();
    const FIntPoint Size = Viewport && Viewport->Viewport ? Viewport->Viewport->GetSizeXY() : FIntPoint(0,0);
    return Size.X > 0 && Size.Y > 0 ? double(Size.X) / Size.Y : 16. / 9.;
}

double VerticalTan(double HorizontalFov, double Aspect)
{
    return FMath::Tan(FMath::DegreesToRadians(HorizontalFov * .5)) / Aspect;
}

double VerticalPosition(const FVector& Point, const FTransform& View, double TanHalf)
{
    const FVector Local = View.InverseTransformPositionNoScale(Point);
    // Outside the camera's forward half-space, projected Y is unavailable.
    return Local.X > 0. ? .5 - Local.Z / (2. * Local.X * TanHalf) : -1.;
}
}

void AMuirMode::ConfigureMotion(const TCHAR* Args)
{
    bWardrobe = FParse::Param(Args, TEXT("Muir030"));
    bMotion = bWardrobe || FParse::Param(Args, TEXT("MuirMotion030"));
    bMotionReport = bTest && FParse::Param(Args, TEXT("MuirMotionReport"));
}

void AMuirMode::FrameBoots(FRotator& Aim, const FVector& Eye, float Dt, float HorizontalFov)
{
    // Tilt the picture about the swept eye. User yaw, the boom, and its obstruction limits stay independent.
    const FVector Facing = FRotator(0., Heading, 0.).Vector();
    const double Ahead = FVector::DotProduct(Feet - Eye, Facing) - 33.;
    double Target = 0.;
    if (Ahead > 0.)
    {
        const double GroundAngle = FMath::RadiansToDegrees(FMath::Atan2(Feet.Z - 2. - Eye.Z, Ahead));
        const double FrameAngle = FMath::RadiansToDegrees(FMath::Atan(.86 * VerticalTan(HorizontalFov, ViewAspect(GetWorld()))));
        const double Assist = 1. - FMath::SmoothStep(-3., 7., Pitch);
        Target = FMath::Clamp(GroundAngle + FrameAngle - Pitch, -11., 0.) * Assist;
    }
    FramePitchOffset = Dt > 0. ? FMath::Lerp(FramePitchOffset, Target, 1. - FMath::Exp(-16. * Dt)) : Target;
    Aim.Pitch = FMath::Max(-70., Aim.Pitch + FramePitchOffset);
}

void AMuirMode::RecordMotion()
{
    if (!bReady || MotionRows.IsEmpty() || MotionDt <= 0.) return;
    const FTransform View = Camera->GetActorTransform();
    const FVector Eye = View.GetLocation();
    const FRotator Aim = View.Rotator();
    const double Aspect = ViewAspect(GetWorld()), Fov = Camera->GetCameraComponent()->FieldOfView;
    MotionTime += MotionDt;
    MotionRows += FString::Printf(TEXT("%d,%.5f,%.6f,%d,%d,%s,%.3f,%.5f,%.3f,%.3f,%.5f,%.4f,")
        TEXT("%.3f,%.3f,%.3f,%.4f,%.4f,%d,%d,%d"),
        MotionFrame++, MotionTime, MotionDt, Frames-1, RunTrial, *GetNameSafe(Current.Get()), Speed, Phase, Aim.Yaw,
        Aim.Pitch, Aspect, Fov, Eye.X, Eye.Y, Eye.Z, Boom, SafeBoom, Detective->IsHidden(), bInspect, Soles.bCalibrated);
    const FName FeetBones[] = {TEXT("foot_l"), TEXT("foot_r")};
    const FName BallBones[] = {TEXT("ball_l"), TEXT("ball_r")};
    for (int32 Side = 0; Side < 2; ++Side)
    {
        const FVector Heel = Body->GetSocketTransform(FeetBones[Side]).TransformPosition(Soles.Boots[Side].Heel);
        const FName ToeBone = Soles.Boots[Side].bToeUsesBall ? BallBones[Side] : FeetBones[Side];
        const FVector Toe = Body->GetSocketTransform(ToeBone).TransformPosition(Soles.Boots[Side].Toe);
        for (const FVector& Point : {Heel, Toe})
        {
            const double Gap = Point.Z - MuirGroundHeight(Point.X, Point.Y);
            MotionRows += FString::Printf(TEXT(",%.4f,%.4f,%.4f,%.4f,%.6f"), Point.X, Point.Y, Point.Z, Gap,
                VerticalPosition(Point, View, VerticalTan(Fov, Aspect)));
        }
    }
    MotionRows += TEXT("\n");
    MotionDt = 0.f;
}

bool AMuirMode::SaveMotion() const
{
    const bool bSaved = MotionFrame > 0 && FFileHelper::SaveStringToFile(MotionRows,
        *(Output/TEXT("motion.csv")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    UE_LOG(LogTemp, Display, TEXT("DC030 motion samples=%d calibrated=%d saved=%d"), MotionFrame, Soles.bCalibrated, bSaved);
    return bSaved;
}
