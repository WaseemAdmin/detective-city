#include "MuirMode.h"
#include "Camera/CameraActor.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "InputKeyEventArgs.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"

void AMuirMode::StartChecks()
{
    const FString Folder = bControlsTest ? TEXT("MuirControls-") + FGuid::NewGuid().ToString() : FString(TEXT("MuirTest"));
    Output = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/Folder);
    UE_LOG(LogTemp, Display, TEXT("DC024 output=%s"), *Output);
    IFileManager::Get().MakeDirectory(*Output, true);
    Rows = TEXT("step,elapsed_s,x,y,z,yaw,blocked,foot_l_x,foot_l_y,foot_l_z,pose_s\n");
    UpdateCamera(true);
}

void AMuirMode::Advance(const TCHAR* Photo)
{
    if (Photo)
    {
        const FString File = Output / (FString(Photo) + TEXT(".png"));
        FScreenshotRequest::RequestScreenshot(File,false,false);
        UE_LOG(LogTemp, Display, TEXT("DC024 requested %s at feet %s"), Photo, *Feet.ToString());
    }
    Elapsed = 0;
    bSentF = bReadF = false;
    ++Step;
}

void AMuirMode::CheckPitch()
{
    const double Original = Pitch;
    Pitch = 43;
    UpdateCamera();
    const double Low = Camera->GetActorLocation().Z;
    Pitch = -64;
    UpdateCamera();
    const double High = Camera->GetActorLocation().Z;
    Pitch = Original;
    UpdateCamera();
    bClearance = Low > 13 && High < 223 && High > Low;
    UE_LOG(LogTemp, Display, TEXT("DC024 workshop pitch +43 eyeZ=%.2f -64 eyeZ=%.2f clearance=%d"),
        Low, High, bClearance);
}

void AMuirMode::CheckF(float Dt)
{
    if (!bSentF)
    {
        Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::F, IE_Pressed, 1.f));
        bSentF = true;
    }
    ReadControls(Dt);
    if (!bReadF && Player->WasInputKeyJustPressed(EKeys::F))
    {
        bReadF = true;
        Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::F, IE_Released, 0.f));
        UE_LOG(LogTemp, Display, TEXT("DC024 F step=%d rangeCm=%.2f inspecting=%d"),
            Step, FVector::Dist2D(Feet, FVector(185,2580,0)), bInspect);
    }
}

void AMuirMode::CheckRoute(float Dt)
{
    if (bControlsTest && Step == 13)
    {
        CheckControls(Dt);
        return;
    }
    Elapsed += Dt;
    const FVector Foot = Body->GetSocketTransform(TEXT("foot_l"),RTS_Component).GetLocation();
    Rows += FString::Printf(TEXT("%d,%.4f,%.2f,%.2f,%.2f,%.1f,%d,%.3f,%.3f,%.3f,%.4f\n"),
        Step,Elapsed,Feet.X,Feet.Y,Feet.Z,Heading,int(bBlocked),Foot.X,Foot.Y,Foot.Z,Phase);
    const FVector Before = Feet;
    switch (Step)
    {
    case 0:
        FirstFoot = Foot;
        if (Elapsed >= 3.) Advance(TEXT("Street"));
        break;
    case 1:
    case 6:
        Travel(Dt,1,0);
        UpdateCamera();
        LegExcursion = FMath::Max(LegExcursion, FVector::Dist(Foot, FirstFoot));
        if (Elapsed >= .58) Advance(bIndoor ? TEXT("RoomWalk") : TEXT("StreetWalk"));
        break;
    case 2:
    case 7:
        Travel(Dt,1,0);
        UpdateCamera();
        LegExcursion = FMath::Max(LegExcursion, FVector::Dist(Foot, FirstFoot));
        if (bBlocked || Elapsed > 6.)
        {
            if (bIndoor) bRoomHit = bBlocked && Feet.Y > 2500 && Feet.Y < 2600;
            else bStreetHit = bBlocked && Feet.X > 400 && Feet.X < 500;
            Advance();
        }
        break;
    case 3:
    case 8:
        Travel(Dt,0,0);
        UpdateCamera();
        if (Elapsed > .4) StopDrift += FVector::Dist(Feet, Before);
        if (Elapsed > .9) Advance(bIndoor ? TEXT("RoomStop") : TEXT("StreetStop"));
        break;
    case 4:
        Travel(Dt,0,FMath::Min(90.*Dt,90.-Heading));
        UpdateCamera();
        if (Elapsed > 1.4)
        {
            bTurned = FMath::Abs(Heading-90.) < .1;
            Advance(TEXT("StreetTurn"));
        }
        break;
    case 5:
        if (!bIndoor)
        {
            Enter(true);
            CheckPitch();
        }
        CheckF(Dt);
        if (Elapsed > 2.)
        {
            bFarRejected = bReadF && !bInspect && FVector::Dist2D(Feet, FVector(185,2580,0)) >= 185.;
            Advance(TEXT("Workshop"));
        }
        break;
    case 9:
        // The stop against the regulator can straddle the interaction radius.
        // Walk alongside it towards the bench and brake before testing F.
        Travel(Dt, Feet.X < 18. ? 1.f : 0.f, -Heading);
        UpdateCamera();
        if ((Feet.X >= 18. && Speed == 0.) || Elapsed > 1.5) Advance();
        break;
    case 10:
        CheckF(Dt);
        if (Elapsed > 1.8)
        {
            bOpened = bReadF && bInspect && FVector::Dist2D(Feet, FVector(185,2580,0)) < 185.;
            Advance(bOpened ? TEXT("Watch") : nullptr);
        }
        break;
    case 11:
        CheckF(Dt);
        if (Elapsed > .45)
        {
            bClosed = bOpened && bReadF && !bInspect;
            InspectY = Feet.Y;
            Travel(Dt,0,-90.-Heading);
            Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::S, IE_Pressed, 1.f));
            Advance();
        }
        break;
    case 12:
        ReadControls(Dt);
        if (Elapsed > .65)
        {
            Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::S, IE_Released, 0.f));
            bResumed = bClosed && Feet.Y > InspectY + 10.;
            Advance();
        }
        break;
    default:
        if (Elapsed > .7 && !FScreenshotRequest::IsScreenshotRequested()) FinishChecks();
        return;
    }
    if (Step != 5 && Step != 6) DistanceWalked += FVector::Dist2D(Feet,Before);
}

void AMuirMode::FinishChecks()
{
    bReady = false;
    const bool bSaved = FFileHelper::SaveStringToFile(Rows, *(Output/TEXT("route.csv")),
        FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    const bool bPass = bControlsOK && bSaved && bStreetHit && bRoomHit && bTurned && LegExcursion > 10 && StopDrift < .5
        && bClearance && bFarRejected && bOpened && bClosed && bResumed;
    UE_LOG(LogTemp, Display, TEXT("DC024 clearance=%d farRejected=%d opened=%d closed=%d resumed=%d"),
        bClearance, bFarRejected, bOpened, bClosed, bResumed);
    UE_LOG(LogTemp, Display, TEXT("DC024 test=%s streetHit=%d roomHit=%d turned=%d stopDriftCm=%.3f footExcursionCm=%.2f distanceCm=%.1f csv=%d"),
        bPass ? TEXT("PASS") : TEXT("FAIL"), bStreetHit, bRoomHit, bTurned, StopDrift, LegExcursion, DistanceWalked, bSaved);
    FPlatformMisc::RequestExit(false);
}
