#pragma once

#include "CoreMinimal.h"

struct FCompactPose;
class USkeletalMeshComponent;

struct FMuirBoot
{
    FVector Heel = FVector::ZeroVector;
    FVector Toe = FVector::ZeroVector;
    bool bToeUsesBall = true;
};

struct FMuirSoles
{
    FMuirBoot Boots[2];
    bool bCalibrated = false;
    double Lift = 0.;
    bool bHasLift = false;
    bool Load(const FString& Path, const USkeletalMeshComponent& Body, const FString& ShoeAsset);
};

struct FMuirPlant
{
    FVector Anchor = FVector::ZeroVector;
    FVector Previous[2] = {FVector::ZeroVector, FVector::ZeroVector};
    FVector Correction = FVector::ZeroVector;
    bool bSampled = false;
    int32 Point = INDEX_NONE;
};

double MuirGroundHeight(double X, double Y);
void ApplyMuirContact(FCompactPose& Pose, const FTransform& ComponentToWorld,
    const FMuirSoles& Soles, FMuirPlant (&Plants)[2], float Dt, bool bAllowPlant);
