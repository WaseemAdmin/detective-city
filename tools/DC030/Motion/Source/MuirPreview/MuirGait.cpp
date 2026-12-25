#include "MuirGait.h"
#include "Animation/AnimInstanceProxy.h"
#include "Animation/AnimationPoseData.h"
#include "Animation/AnimSequence.h"
#include "AnimationRuntime.h"

namespace
{
// The mode retains idle, walk, reverse and run for the lifetime of the preview.
struct FGaitSample
{
    UAnimSequence* Sequence = nullptr;
    double Time = 0;
    float Weight = 0;
};

struct FMuirGaitProxy final : FAnimInstanceProxy
{
    using FAnimInstanceProxy::FAnimInstanceProxy;
    FGaitSample Samples[4];
    FMuirSoles Soles;
    FMuirPlant Plants[2];
    FTransform ComponentToWorld;
    float StepSeconds = 0.f;
    bool bAllowPlant = false;

    bool Evaluate(FPoseContext& Output) override
    {
        FAnimationPoseData Pose(Output);
        float Total = 0;
        for (const FGaitSample& Sample : Samples)
        {
            if (!Sample.Sequence || Sample.Weight <= 0) continue;
            const FAnimExtractContext At(Sample.Time, Sample.Sequence->bEnableRootMotion, {}, true);
            if (Total == 0)
                Sample.Sequence->GetAnimationPose(Pose, At);
            else
            {
                FPoseContext Other(Output);
                FAnimationPoseData Next(Other);
                Sample.Sequence->GetAnimationPose(Next, At);
                FAnimationRuntime::BlendTwoPosesTogetherInPlace(Pose, Next, Total / (Total + Sample.Weight));
            }
            Total += Sample.Weight;
        }
        if (Total == 0) Output.ResetToRefPose();
        if (Total > 0) ApplyMuirContact(Output.Pose, ComponentToWorld, Soles, Plants, StepSeconds, bAllowPlant);
        StepSeconds = 0.f;
        return true;
    }
};
}

FAnimInstanceProxy* UMuirGait::CreateAnimInstanceProxy()
{
    return new FMuirGaitProxy(this);
}

void UMuirGait::SetMotion(const FMuirSoles& Soles, const FTransform& Transform, bool bCorrect, bool bPlant)
{
    auto& Proxy = GetProxyOnGameThread<FMuirGaitProxy>();
    Proxy.Soles = bCorrect ? Soles : FMuirSoles{};
    Proxy.ComponentToWorld = Transform;
    Proxy.bAllowPlant = bPlant;
    bUseMotion = bCorrect;
}

double UMuirGait::Drive(UAnimSequence* Sequence, double Advance, float Dt)
{
    // Retain the outgoing pose during braking and rapid changes of direction.
    // A spawn or area reset (Dt == 0) should land directly on the idle pose.
    auto& Proxy = GetProxyOnGameThread<FMuirGaitProxy>();
    const float Decay = Dt > 0 ? FMath::Exp(-Dt / .045f) : 0.f;
    FGaitSample* Target = nullptr;
    float Remaining = 1.f;
    for (auto& Sample : Proxy.Samples)
    {
        if (Sample.Sequence == Sequence) Target = &Sample;
        else
        {
            Sample.Weight *= Decay;
            if (Sample.Weight < .002f) Sample = {};
            if (!Target && !Sample.Sequence) Target = &Sample;
            Remaining -= Sample.Weight;
        }
    }
    check(Target);
    // A one-frame interruption must resume the still-weighted pose.
    double Previous = Dt > 0 && Target->Sequence == Sequence ? Target->Time : 0.;
    // Keep outgoing phase for a new moving clip. A clip still blending out resumes its own phase.
    if (bUseMotion && Dt > 0 && Advance > 0. && Target->Sequence != Sequence && PriorMovingClip)
        Previous = PriorPhase * Sequence->GetPlayLength();
    const double Time = FMath::Fmod(Previous + Advance, double(Sequence->GetPlayLength()));
    *Target = {Sequence, Time, Remaining};
    if (bUseMotion && Advance > 0.)
    {
        PriorMovingClip = Sequence;
        PriorPhase = Time / Sequence->GetPlayLength();
    }
    Proxy.StepSeconds = Dt;
    return Time;
}
