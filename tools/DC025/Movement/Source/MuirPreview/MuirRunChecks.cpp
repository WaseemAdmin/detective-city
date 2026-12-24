#include "MuirMode.h"
#include "Animation/AnimSequence.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "Misc/FileHelper.h"
#include "UnrealClient.h"

namespace
{
enum ERunKeys { W = 1, A = 2, S = 4, D = 8, LS = 16, RS = 32 };

struct FRunTrial
{
    const TCHAR* Label;
    int32 Keys;
    double Duration;
    double ExpectedSpeed;
    double Yaw;
};

const FKey& TrialKey(int32 Index)
{
    static const FKey Keys[] = { EKeys::W,EKeys::A,EKeys::S,EKeys::D,EKeys::LeftShift,EKeys::RightShift };
    return Keys[Index];
}
}

void AMuirMode::SendRunKeys(int32 Keys)
{
    for (int32 I=0; I<6; ++I)
    {
        if (!((Keys ^ SentKeys) & (1 << I))) continue;
        const bool Down = (Keys & (1 << I)) != 0;
        Player->InputKey(FInputKeyEventArgs::CreateSimulated(TrialKey(I),
            Down ? IE_Pressed : IE_Released, Down ? 1.f : 0.f));
    }
    SentKeys = Keys;
}

void AMuirMode::RecordRun(float Dt, const TCHAR* Label, int32 Down)
{
    if (RunRows.IsEmpty())
        RunRows = TEXT("trial,t,dt,keys,x,y,z,yaw,body_yaw,speed,clip,phase,blocked,hidden,")
                  TEXT("foot_x,foot_y,foot_z,hand_x,hand_y,hand_z,boom,safe_boom\n");
    const FVector Foot = Body->GetSocketTransform(TEXT("foot_l"),RTS_Component).GetLocation();
    const FVector Hand = Body->GetSocketTransform(TEXT("hand_l"),RTS_Component).GetLocation();
    RunRows += FString::Printf(TEXT("%s,%.5f,%.6f,%d,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%s,%.5f,%d,%d,")
        TEXT("%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.4f,%.4f\n"), Label,Elapsed,Dt,Down,Feet.X,Feet.Y,Feet.Z,
        Heading,BodyYaw,Speed,*GetNameSafe(Current.Get()),Phase,bBlocked,Detective->IsHidden(),
        Foot.X,Foot.Y,Foot.Z,Hand.X,Hand.Y,Hand.Z,Boom,SafeBoom);
}

void AMuirMode::CheckRun(float Dt)
{
    // Continue on the returned street. Turn the view between trials so diagonals
    // run along the lane. W stays down through each Shift press and release.
    static const FRunTrial Trials[] = {
        {TEXT("West"),0,.5,0,180}, {TEXT("Walk"),W,.43,142,180},
        {TEXT("LeftRun"),W|LS,.86,RunSpeed,180}, {TEXT("LeftRelease"),W,.45,142,180},
        {TEXT("StopWest"),0,.4,0,180}, {TEXT("East"),0,.5,0,0},
        {TEXT("RightRun"),W|RS,.95,RunSpeed,0}, {TEXT("RightRelease"),W,.45,142,0},
        {TEXT("StopEast"),0,.4,0,0}, {TEXT("AimWA"),0,.5,0,45},
        {TEXT("WA"),W|A|LS,.72,RunSpeed,45}, {TEXT("StopWA"),0,.65,0,45},
        {TEXT("AimWD"),0,.5,0,135}, {TEXT("WD"),W|D|RS,.89,RunSpeed,135},
        {TEXT("StopWD"),0,.65,0,135}, {TEXT("Across"),0,.5,0,-90},
        {TEXT("SideA"),A|LS,.48,142,-90}, {TEXT("StopA"),0,.4,0,-90},
        {TEXT("SideD"),D|RS,.70,142,-90}, {TEXT("StopD"),0,.4,0,-90},
        {TEXT("AimS"),0,.5,0,0}, {TEXT("Backward"),S|LS,.45,93,0},
        {TEXT("StopS"),0,.4,0,0}, {TEXT("AimSA"),0,.5,0,-45},
        {TEXT("SA"),S|A|RS,.45,93,-45}, {TEXT("StopSA"),0,.4,0,-45},
        {TEXT("AimSD"),0,.5,0,45}, {TEXT("SD"),S|D|LS,.45,93,45},
        {TEXT("StopSD"),0,.4,0,45}, {TEXT("Cancel"),W|S|RS,.35,0,45},
        {TEXT("Idle"),0,.4,0,45},
        {TEXT("AimReversal"),0,.5,0,0}, {TEXT("LeadIn"),W|LS,.92,RunSpeed,0},
        {TEXT("MouseReverse"),W|LS,1.22,RunSpeed,180}, {TEXT("Brake"),0,.65,0,180}
    };
    if (RunTrial == UE_ARRAY_COUNT(Trials))
    {
        if (FScreenshotRequest::IsScreenshotRequested()) return;
        const bool Saved = FFileHelper::SaveStringToFile(RunRows, *(Output/TEXT("run.csv")),
            FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
        FinishChecks(bRunPass && Saved && RunShots == 4);
        return;
    }

    const auto& Test = Trials[RunTrial];
    if (Elapsed == 0.)
    {
        SendRunKeys(Test.Keys);
        if (FMath::Abs(FRotator::NormalizeAxis(Test.Yaw - Heading)) > .01) AimAt(Test.Yaw);
    }
    Elapsed += Dt;
    const FVector Before = Feet;
    const double OldBoom = Boom;
    ReadControls(Dt);
    int32 Down = 0;
    for (int32 I=0; I<6; ++I)
        if (Player->IsInputKeyDown(TrialKey(I))) Down |= 1 << I;
    RecordRun(Dt,Test.Label,Down);
    bRunPass &= !bBlocked && FVector::Dist2D(Before,Feet) <= RunSpeed * Dt + .01;
    bRunPass &= Boom <= SafeBoom + .001 && Boom - OldBoom <= FMath::Min(300.*Dt,10.) + .001;
    if (SafeBoom < OldBoom) bRunPass &= FMath::Abs(Boom-SafeBoom) < .001;
    if (RunTrial == 2 && RunShots < 4 && Elapsed >= .34 + .145 * RunShots &&
        Current == Run && !Detective->IsHidden() && !FScreenshotRequest::IsScreenshotRequested())
    {
        const FString File = FString::Printf(TEXT("Run_%02d.png"), ++RunShots);
        FScreenshotRequest::RequestScreenshot(Output / File,false,false);
        UE_LOG(LogTemp,Display,TEXT("DC025 shot=%s t=%.4f phase=%.4f feet=%s"),*File,Elapsed,Phase,*Feet.ToString());
    }
    if (Elapsed < Test.Duration) return;
    const UAnimSequence* Expected = Test.ExpectedSpeed == RunSpeed ? Run.Get() :
        Test.ExpectedSpeed == 0 ? Idle.Get() : Test.ExpectedSpeed == 93 ? Reverse.Get() : Walk.Get();
    bool Pass = Down == Test.Keys && FMath::Abs(Speed - Test.ExpectedSpeed) < .1 &&
        Current.Get() == Expected && FMath::Abs(FRotator::NormalizeAxis(Heading - Test.Yaw)) < .01;
    if (Test.ExpectedSpeed > 0.)
    {
        const FVector Local(int(bool(Down&W))-int(bool(Down&S)), int(bool(Down&D))-int(bool(Down&A)), 0);
        const FVector ExpectedDir = FRotator(0,Test.Yaw,0).RotateVector(Local.GetSafeNormal());
        const double Facing = ExpectedDir.Rotation().Yaw + ((Down&S) ? 180. : 0.);
        Pass &= (Feet-Before).GetSafeNormal2D().Equals(ExpectedDir,.001) &&
            FMath::Abs(FRotator::NormalizeAxis(BodyYaw - Facing)) < 1.;
    }
    bRunPass &= Pass;
    UE_LOG(LogTemp,Display,TEXT("DC025 run=%s pass=%d keys=%d speed=%.2f clip=%s feet=%s"),
        Test.Label,Pass,Down,Speed,*GetNameSafe(Current.Get()),*Feet.ToString());
    Elapsed = 0;
    bSent = false;
    ++RunTrial;
}
