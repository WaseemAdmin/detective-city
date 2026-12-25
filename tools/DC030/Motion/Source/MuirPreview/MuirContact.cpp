#include "MuirContact.h"
#include "BonePose.h"
#include "Components/SkeletalMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "TwoBoneIK.h"

namespace
{
struct FLegNames
{
    FName Thigh, Calf, Foot, Ball;
};

const FLegNames Legs[] = {
    {TEXT("thigh_l"), TEXT("calf_l"), TEXT("foot_l"), TEXT("ball_l")},
    {TEXT("thigh_r"), TEXT("calf_r"), TEXT("foot_r"), TEXT("ball_r")}
};

bool ReadPoint(const FJsonValue& Value, FVector& Point)
{
    const TArray<TSharedPtr<FJsonValue>>* Values = nullptr;
    if (!Value.TryGetArray(Values) || Values->Num() != 3) return false;
    for (int32 Axis = 0; Axis < 3; ++Axis)
        if (!(*Values)[Axis]->TryGetNumber(Point[Axis]) || !FMath::IsFinite(Point[Axis])) return false;
    return Point.Size() <= 45.;
}

bool ReadTread(const FJsonObject& Side, const TCHAR* Key, FName Foot, FName Ball, FVector& Point, bool& bUsesBall)
{
    const TSharedPtr<FJsonObject>* Tread = nullptr;
    const TArray<TSharedPtr<FJsonValue>>* Samples = nullptr;
    FString Name;
    if (!Side.TryGetObjectField(Key, Tread) || !Tread->IsValid() ||
        !(*Tread)->TryGetStringField(TEXT("bone"), Name) ||
        !(*Tread)->TryGetArrayField(TEXT("bone_local_cm"), Samples) ||
        Samples->Num() < 3 || Samples->Num() > 32)
        return false;
    const FName Bone(*Name);
    if (Bone != Foot && Bone != Ball) return false;
    bUsesBall = Bone != Foot;
    TArray<FVector, TInlineAllocator<8>> Points;
    FVector Centre = FVector::ZeroVector;
    for (const auto& Sample : *Samples)
    {
        FVector Vertex;
        if (!ReadPoint(*Sample, Vertex)) return false;
        Points.Add(Vertex);
        Centre += Vertex;
    }
    Centre /= Points.Num();
    Point = Points[0];
    for (const FVector& Vertex : Points)
        if (FVector::DistSquared(Vertex, Centre) < FVector::DistSquared(Point, Centre)) Point = Vertex;
    return true;
}

FVector ContactOffset(FMuirPlant& Plant, const FVector (&Points)[2], float Dt, bool bAllowPlant)
{
    constexpr double MaxLockDistance = 7.;
    const double Gaps[] = {Points[0].Z - MuirGroundHeight(Points[0].X, Points[0].Y),
        Points[1].Z - MuirGroundHeight(Points[1].X, Points[1].Y)};
    const int32 Low = Gaps[0] <= Gaps[1] ? 0 : 1;
    if (Plant.Point != INDEX_NONE &&
        (!bAllowPlant || Gaps[Plant.Point] > 4. ||
        FVector::Dist2D(Plant.Anchor, Points[Plant.Point]) > MaxLockDistance))
    {
        Plant.Point = INDEX_NONE;
        Plant.bSampled = false;
    }

    if (Plant.Point == INDEX_NONE && bAllowPlant && Plant.bSampled &&
        Gaps[Low] >= -6. && Gaps[Low] <= 2. &&
        FVector::Dist2D(Points[Low], Plant.Previous[Low]) <= 70. * Dt &&
        FMath::Abs(Points[Low].Z - Plant.Previous[Low].Z) <= 35. * Dt)
    {
        Plant.Point = Low;
        Plant.Anchor = Points[Low];
    }
    FVector Offset(0, 0, FMath::Clamp(-Gaps[Low], 0., 5.));
    if (Plant.Point != INDEX_NONE)
    {
        const FVector Drift = Plant.Anchor - Points[Plant.Point];
        Offset.X = Drift.X;
        Offset.Y = Drift.Y;
        // Resolve both sole points against their own ground heights after the XY shift.
        const auto GapAfterShift = [&Offset](const FVector& P)
        {
            return P.Z - MuirGroundHeight(P.X + Offset.X, P.Y + Offset.Y);
        };
        Offset.Z = FMath::Clamp(-FMath::Min(GapAfterShift(Points[0]), GapAfterShift(Points[1])), -4., 5.);
    }
    Plant.Correction = FMath::Lerp(Plant.Correction, Offset, 1. - FMath::Exp(-28. * Dt));
    for (int32 Point = 0; Point < 2; ++Point) Plant.Previous[Point] = Points[Point];
    Plant.bSampled = true;
    return Plant.Correction;
}

FCompactPoseBoneIndex Find(const FBoneContainer& Bones, FName Name)
{
    const int32 Index = Bones.GetPoseBoneIndexForBoneName(Name);
    return Index == INDEX_NONE ? FCompactPoseBoneIndex(INDEX_NONE)
        : Bones.MakeCompactPoseIndex(FMeshPoseBoneIndex(Index));
}
}

bool FMuirSoles::Load(const FString& Path, const USkeletalMeshComponent& Body, const FString& ShoeAsset)
{
    FString Text, Asset, Units;
    TSharedPtr<FJsonObject> Json;
    const TSharedPtr<FJsonObject>* Sides = nullptr;
    if (!FFileHelper::LoadFileToString(Text, *Path) ||
        !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json) || !Json.IsValid() ||
        !Json->TryGetStringField(TEXT("asset"), Asset) || Asset != ShoeAsset ||
        !Json->TryGetStringField(TEXT("units"), Units) || Units != TEXT("Unreal centimetres") ||
        !Json->TryGetObjectField(TEXT("sides"), Sides) || !Sides->IsValid())
        return false;
    bHasLift = Json->TryGetNumberField(TEXT("lift_cm"), Lift);
    if (Json->HasField(TEXT("lift_cm")) && (!bHasLift || !FMath::IsFinite(Lift) || FMath::Abs(Lift) > 10.))
        return false;
    for (int32 Side = 0; Side < 2; ++Side)
    {
        const FLegNames& Leg = Legs[Side];
        const TSharedPtr<FJsonObject>* Tread = nullptr;
        bool bHeelUsesBall = false;
        if (!(*Sides)->TryGetObjectField(Side == 0 ? TEXT("l") : TEXT("r"), Tread) || !Tread->IsValid() ||
            !ReadTread(**Tread, TEXT("rear_heel"), Leg.Foot, Leg.Foot, Boots[Side].Heel, bHeelUsesBall) ||
            !ReadTread(**Tread, TEXT("forefoot"), Leg.Foot, Leg.Ball, Boots[Side].Toe, Boots[Side].bToeUsesBall))
            return false;
        if (Body.GetBoneIndex(Leg.Thigh) == INDEX_NONE ||
            Body.GetParentBone(Leg.Calf) != Leg.Thigh ||
            Body.GetParentBone(Leg.Foot) != Leg.Calf ||
            Body.GetParentBone(Leg.Ball) != Leg.Foot)
            return false;
    }
    bCalibrated = true;
    return true;
}

double MuirGroundHeight(double X, double Y)
{
    const double Grade = .04 * X;
    if (Y <= 300.) return Grade - .015 * FMath::Abs(Y);
    if (Y < 318.) return Grade - .25 * (318. - Y);
    return FMath::Lerp(Grade, 2., FMath::Clamp((Y - 440.)/40., 0., 1.));
}

void ApplyMuirContact(FCompactPose& Pose, const FTransform& ComponentToWorld,
    const FMuirSoles& Soles, FMuirPlant (&Plants)[2], float Dt, bool bAllowPlant)
{
    if (!Soles.bCalibrated) return;
    const FBoneContainer& Bones = Pose.GetBoneContainer();
    FCSPose<FCompactPose> Component;
    Component.InitPose(Pose);
    for (int32 Leg = 0; Leg < 2; ++Leg)
    {
        const FLegNames& Names = Legs[Leg];
        const auto HipIndex = Find(Bones, Names.Thigh);
        const auto KneeIndex = Find(Bones, Names.Calf);
        const auto AnkleIndex = Find(Bones, Names.Foot);
        const auto BallIndex = Find(Bones, Names.Ball);
        if (HipIndex.GetInt() == INDEX_NONE || KneeIndex.GetInt() == INDEX_NONE ||
            AnkleIndex.GetInt() == INDEX_NONE || BallIndex.GetInt() == INDEX_NONE)
        {
            Plants[Leg] = {};
            continue;
        }
        FTransform Hip = Component.GetComponentSpaceTransform(HipIndex);
        FTransform Knee = Component.GetComponentSpaceTransform(KneeIndex);
        FTransform Ankle = Component.GetComponentSpaceTransform(AnkleIndex);
        const FMuirBoot& Boot = Soles.Boots[Leg];
        const auto ToeIndex = Boot.bToeUsesBall ? BallIndex : AnkleIndex;
        const FVector Points[] = {
            ComponentToWorld.TransformPosition(Ankle.TransformPosition(Boot.Heel)),
            ComponentToWorld.TransformPosition(Component.GetComponentSpaceTransform(ToeIndex).TransformPosition(Boot.Toe))
        };
        const FVector Offset = Dt > 0. ? ContactOffset(Plants[Leg], Points, Dt, bAllowPlant)
            : Plants[Leg].Correction;
        if (Offset.IsNearlyZero()) continue;
        const FVector Target = Ankle.GetLocation() + ComponentToWorld.InverseTransformVector(Offset);
        const auto Parent = Bones.GetParentBoneIndex(HipIndex);
        const FTransform ParentTransform = Component.GetComponentSpaceTransform(Parent);
        AnimationCore::SolveTwoBoneIK(Hip, Knee, Ankle, Knee.GetLocation(), Target, false, 1., 1.);
        Pose[HipIndex] = Hip.GetRelativeTransform(ParentTransform);
        Pose[KneeIndex] = Knee.GetRelativeTransform(Hip);
        Pose[AnkleIndex] = Ankle.GetRelativeTransform(Knee);
    }
}
