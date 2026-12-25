#include "MuirMode.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"

void AMuirMode::StartChecks()
{
    const FString Folder = TEXT("MuirPassage-") + FGuid::NewGuid().ToString();
    Output = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/Folder);
    IFileManager::Get().MakeDirectory(*Output, true);
    UE_LOG(LogTemp, Display, TEXT("DC025 output=%s"), *Output);
    Rows = TEXT("frame,t,dt,step,actor,x,y,z,body_yaw,speed,blocked,obstacle,inspect,hidden,")
           TEXT("eye_x,eye_y,eye_z,yaw,pitch,hfov,foot_x,foot_y,foot_z,phase,safe_boom,boom\n");
    if (bMotionReport)
        MotionRows = TEXT("sample,t,dt,route_frame,run_trial,clip,speed,phase,yaw,pitch,aspect,hfov,eye_x,eye_y,eye_z,boom,safe_boom,")
            TEXT("hidden,inspect,calibrated,l_heel_x,l_heel_y,l_heel_z,l_heel_gap,l_heel_y01,l_toe_x,l_toe_y,l_toe_z,l_toe_gap,l_toe_y01,")
            TEXT("r_heel_x,r_heel_y,r_heel_z,r_heel_gap,r_heel_y01,r_toe_x,r_toe_y,r_toe_z,r_toe_gap,r_toe_y01\n");
    UpdateCamera(0.f,true);
}

void AMuirMode::Record(float Dt)
{
    const FVector Eye = Camera->GetActorLocation();
    const FRotator Aim = Camera->GetActorRotation();
    const FVector Foot = Body->GetSocketTransform(TEXT("foot_l"),RTS_Component).GetLocation();
    Rows += FString::Printf(TEXT("%d,%.5f,%.6f,%d,%u,%.3f,%.3f,%.3f,%.2f,%.3f,%d,%s,%d,%d,")
        TEXT("%.3f,%.3f,%.3f,%.3f,%.3f,%.4f,%.3f,%.3f,%.3f,%.4f,%.4f,%.4f\n"),
        Frames++,RouteTime,Dt,Step,Detective->GetUniqueID(),Feet.X,Feet.Y,Feet.Z,BodyYaw,Speed,
        bBlocked,*Obstacle.ToString(),bInspect,Detective->IsHidden(),Eye.X,Eye.Y,Eye.Z,Aim.Yaw,Aim.Pitch,
        Camera->GetCameraComponent()->FieldOfView,Foot.X,Foot.Y,Foot.Z,Phase,SafeBoom,Boom);
}

void AMuirMode::Advance(const TCHAR* Photo)
{
    Hold(FKey());
    if (Photo)
    {
        const FString File = Output / (FString(Photo) + TEXT(".png"));
        FScreenshotRequest::RequestScreenshot(File,false,false);
        UE_LOG(LogTemp,Display,TEXT("DC025 shot=%s step=%d frame=%d feet=%s hit=%s"),
            Photo,Step,Frames-1,*Feet.ToString(),*Obstacle.ToString());
    }
    Elapsed = 0;
    bSent = false;
    ++Step;
}

void AMuirMode::FinishChecks(bool bPass)
{
    if (bPass && bTestRun && RunTrial < 0)
    {
        RunTrial = 0;
        Elapsed = 0;
        bSent = false;
        return;
    }
    bReady = false;
    Hold(FKey());
    const bool bSaved = FFileHelper::SaveStringToFile(Rows, *(Output/TEXT("route.csv")),
        FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    bPass &= !bMotionReport || SaveMotion();
    UE_LOG(LogTemp,Display,TEXT("DC025 test=%s step=%d frames=%d feet=%s hit=%s saved=%d"),
        bPass && bSaved ? TEXT("PASS") : TEXT("FAIL"),Step,Frames,*Feet.ToString(),*Obstacle.ToString(),bSaved);
    FPlatformMisc::RequestExit(false);
}
