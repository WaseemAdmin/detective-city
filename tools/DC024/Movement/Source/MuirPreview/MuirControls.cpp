#include "MuirMode.h"
#include "Animation/AnimSequence.h"
#include "Camera/CameraActor.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "Misc/FileHelper.h"
#include "UnrealClient.h"

namespace
{
struct FControlTrial
{
    const TCHAR* Name;
    FKey Key, Other;
    int32 Forward = 0, Side = 0;
};
}

void AMuirMode::CheckControls(float Dt)
{
    static const FControlTrial Tests[] = {
        {TEXT("A"), EKeys::A, {}, 0,-1}, {TEXT("D"), EKeys::D, {}, 0,1},
        {TEXT("W"), EKeys::W, {}, 1}, {TEXT("S"), EKeys::S, {}, -1},
        {TEXT("WA"), EKeys::W, EKeys::A, 1,-1}, {TEXT("WD"), EKeys::W, EKeys::D, 1,1},
        {TEXT("SA"), EKeys::S, EKeys::A, -1,-1}, {TEXT("SD"), EKeys::S, EKeys::D, -1,1},
        {TEXT("WS"), EKeys::W, EKeys::S}, {TEXT("AD"), EKeys::A, EKeys::D},
        {TEXT("Mouse"), EKeys::MouseX, EKeys::MouseY},
        {TEXT("LookWalk"), EKeys::W, {}, 1}, {TEXT("Reset"), EKeys::R, {}},
        {TEXT("Workshop"), EKeys::Tab, {}}, {TEXT("RoomRight"), EKeys::D, {}, 0,1},
        {TEXT("Faster"), EKeys::Equals, {}}, {TEXT("FastMouse"), EKeys::MouseX, EKeys::MouseY},
        {TEXT("Slower"), EKeys::Hyphen, {}}
    };
    if (TrialTime < 0.)
    {
        ReadControls(Dt);
        TrialTime = FMath::Min(0., TrialTime + Dt);
        return;
    }
    if (Trial == UE_ARRAY_COUNT(Tests))
    {
        if (!CheckReversals(Dt)) return;
        if (FScreenshotRequest::IsScreenshotRequested()) return;
        bControlsOK &= FFileHelper::SaveStringToFile(InputRows, *(Output/TEXT("inputs.csv")),
            FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
        FinishChecks();
        return;
    }
    const auto& Test = Tests[Trial];
    const bool bMouse = Test.Key == EKeys::MouseX;
    auto Send = [this,&Test](bool bDown)
    {
        for (const FKey& Key : { Test.Key, Test.Other })
            if (Key.IsValid()) Player->InputKey(FInputKeyEventArgs::CreateSimulated(
                Key, bDown ? IE_Pressed : IE_Released, bDown ? 1.f : 0.f));
    };
    if (TrialTime == 0.)
    {
        LateralFrame = 0;
        // Keep the actual mouse heading for W, then exercise R and Tab without a staged reset.
        const bool bContinue = Trial > 0 && (Tests[Trial-1].Key == EKeys::MouseX ||
            Test.Key == EKeys::R || Test.Key == EKeys::Tab || Tests[Trial-1].Key == EKeys::Tab);
        if (!bContinue) Enter(false);
        StartFeet = Feet;
        StartYaw = Heading;
        StartPitch = Pitch;
        Peak = 0;
        if (bMouse)
        {
            Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX, IE_Axis, 600.f, 1));
            Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseY, IE_Axis, 240.f, 1));
        }
        else Send(true);
    }
    const FVector Before = Feet;
    ReadControls(Dt);
    TrialTime += Dt;
    Peak = FMath::Max(Peak, FVector::Dist2D(Feet, Before)/FMath::Max(.0001, double(Dt)));
    RecordInput(Test.Name,Dt);
    if (TrialTime < (Trial < 2 ? 1.25 : .65)) return;
    if (!bMouse) Send(false);

    const FVector Local = FRotator(0,StartYaw,0).UnrotateVector(Feet - StartFeet);
    const FVector Expected = FVector(Test.Forward,Test.Side,0).GetSafeNormal();
    bool bOK = FMath::Abs(Heading-StartYaw) < .001 && FMath::Abs(Pitch-StartPitch) < .001;
    if (bMouse)
        bOK = FMath::Abs(Heading-StartYaw-6.*Sensitivity) < .02 &&
            FMath::Abs(Pitch-StartPitch-2.4*Sensitivity) < .02 && Peak == 0.;
    else if (Test.Key == EKeys::Equals || Test.Key == EKeys::Hyphen)
        bOK &= Sensitivity == (Test.Key == EKeys::Equals ? 12 : 10) && Peak == 0.;
    else if (Test.Key == EKeys::R)
        bOK = !bIndoor && StartFeet.X > -160 && Feet.Equals(FVector(-165,-47,-7.305), .01) && Heading == 0 && Pitch == -6;
    else if (Test.Key == EKeys::Tab)
        bOK = bIndoor && Feet.Equals(FVector(0,3020,0), .01) && Heading == -90;
    else if (Expected.IsZero())
        bOK &= Peak == 0. && Player->IsInputKeyDown(Test.Key) && Player->IsInputKeyDown(Test.Other);
    else
    {
        const auto* Desired = Test.Forward < 0 ? Reverse.Get() : Walk.Get();
        const double TargetYaw = StartYaw + Expected.Rotation().Yaw + (Test.Forward < 0 ? 180. : 0.);
        const double VisibleYaw = Body->GetComponentRotation().Yaw + 90.;
        bOK &= FMath::Abs(FRotator::NormalizeAxis(VisibleYaw - TargetYaw)) < 1.;
        bOK &= Local.Size2D() > 25 && Local.GetSafeNormal2D().Equals(Expected,.001)
            && FMath::Abs(Peak - (Test.Forward < 0 ? 93. : 142.)) < .1 && Current.Get() == Desired;
        if (Trial < 2) bOK &= LateralFrame == 6;
    }
    const FRotator View = Camera->GetActorRotation();
    bOK &= FMath::Abs(View.Yaw-Heading) < .01 && FMath::Abs(View.Pitch-Pitch) < .01;
    bControlsOK &= bOK;
    UE_LOG(LogTemp, Display, TEXT("DC024 input=%s pass=%d forward=%.2f side=%.2f peak=%.2f yaw=%.3f pitch=%.3f clip=%s"),
        Test.Name,bOK,Local.X,Local.Y,Peak,Heading,Pitch,*GetNameSafe(Current.Get()));
    ++Trial;
    TrialTime = -.4;
}
