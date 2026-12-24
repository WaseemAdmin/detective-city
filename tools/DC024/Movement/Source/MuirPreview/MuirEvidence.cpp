#include "MuirMode.h"
#include "Animation/AnimSequence.h"
#include "Camera/CameraActor.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerInput.h"
#include "UnrealClient.h"

void AMuirMode::RecordInput(const TCHAR* Name, float Dt)
{
    static const FName Bones[] = { TEXT("pelvis"), TEXT("spine_05"), TEXT("upperarm_l"), TEXT("upperarm_r"),
        TEXT("hand_l"), TEXT("hand_r"), TEXT("foot_l"), TEXT("foot_r") };
    if (InputRows.IsEmpty())
    {
        InputRows = TEXT("trial,t,dt,actor_x,actor_y,actor_z,body_yaw,yaw,pitch,clip,phase,raw_x,raw_y,scaled_x,scaled_y,gain,photo");
        for (const FName& Bone : Bones)
        {
            bControlsOK &= Body->DoesSocketExist(Bone);
            const FString Label = Bone.ToString();
            InputRows += FString::Printf(TEXT(",%s_x,%s_y,%s_z"),*Label,*Label,*Label);
        }
        InputRows += TEXT("\n");
    }
    FString Photo;
    if (Trial < 2 && LateralFrame < 6 && TrialTime >= .2 * (1 + LateralFrame)
        && !FScreenshotRequest::IsScreenshotRequested())
    {
        Photo = FString::Printf(TEXT("%s_%02d.png"), Name, ++LateralFrame);
        FScreenshotRequest::RequestScreenshot(Output / Photo, false, false);
    }
    const FVector Position = Detective->GetActorLocation();
    const FRotator View = Camera->GetActorRotation();
    float X = 0, Y = 0;
    Player->GetInputMouseDelta(X,Y);
    InputRows += FString::Printf(TEXT("%s,%.6f,%.6f,%.3f,%.3f,%.3f,%.4f,%.5f,%.5f,%s,%.4f,%.4f,%.4f,%.4f,%.4f,%.2f,%s"),
        Name,TrialTime,Dt,Position.X,Position.Y,Position.Z,FRotator::NormalizeAxis(Body->GetComponentRotation().Yaw+90.),
        View.Yaw,View.Pitch,*GetNameSafe(Current.Get()),Phase,Player->PlayerInput->GetRawKeyValue(EKeys::MouseX),
        Player->PlayerInput->GetRawKeyValue(EKeys::MouseY),X,Y,.01*Sensitivity,*Photo);
    // Component space removes actor translation and facing from the measured swing.
    for (const FName& Bone : Bones)
    {
        const FVector Point = Body->GetSocketTransform(Bone, RTS_Component).GetLocation();
        InputRows += FString::Printf(TEXT(",%.3f,%.3f,%.3f"), Point.X,Point.Y,Point.Z);
    }
    InputRows += TEXT("\n");
}
