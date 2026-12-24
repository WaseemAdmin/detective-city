#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "MuirGait.generated.h"

UCLASS(Transient)
class UMuirGait : public UAnimInstance
{
    GENERATED_BODY()

public:
    double Drive(UAnimSequence* Sequence, double Advance, float Dt);
    FAnimInstanceProxy* CreateAnimInstanceProxy() override;
};
