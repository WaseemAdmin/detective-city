#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "MuirContact.h"
#include "MuirGait.generated.h"

UCLASS(Transient)
class UMuirGait : public UAnimInstance
{
    GENERATED_BODY()

public:
    double Drive(UAnimSequence* Sequence, double Advance, float Dt);
    void SetMotion(const FMuirSoles& Soles, const FTransform& Transform, bool bCorrect, bool bPlant);
    FAnimInstanceProxy* CreateAnimInstanceProxy() override;

private:
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> PriorMovingClip;
    double PriorPhase = 0.;
    bool bUseMotion = false;
};
