#include "MuirMode.h"
#include "Animation/AnimSequence.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"

bool AMuirMode::CheckReversals(float Dt)
{
    auto Send = [this](const FKey& Key, bool Down)
    {
        Player->InputKey(FInputKeyEventArgs::CreateSimulated(Key, Down ? IE_Pressed : IE_Released, Down ? 1.f : 0.f));
    };
    auto Mouse = [this]()
    {
        Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX, IE_Axis, 120.f, 1));
        Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseY, IE_Axis, 80.f, 1));
    };
    if (SequenceStep == 0)
    {
        Enter(false);
        Send(EKeys::A,true);
        ++SequenceStep;
    }
    SequenceTime += Dt;
    if (SequenceTime > 5.)
    {
        UE_LOG(LogTemp, Error, TEXT("DC024 reversal timeout at step %d"),SequenceStep);
        bControlsOK = false;
        return true;
    }
    const FVector Before = Feet;
    ReadControls(Dt);
    TrialTime += Dt;
    RecordInput(SequenceStep <= 2 ? TEXT("PivotAD") : SequenceStep <= 5 ? TEXT("WalkWSW") :
        SequenceStep == 6 ? TEXT("ResetHeld") : TEXT("TabHeld"),Dt);
    switch (SequenceStep)
    {
    case 1:
        if (TrialTime > .55)
        {
            bControlsOK &= BodyYaw < -89 && Speed > 140;
            Send(EKeys::A,false);
            Send(EKeys::D,true);
            ++SequenceStep;
        }
        break;
    case 2:
        bBraked |= Speed == 0.;
        if (Feet.Y > Before.Y) bControlsOK &= bBraked && BodyYaw >= 0.;
        if (TrialTime > 1.35)
        {
            const bool bTurn = bBraked && BodyYaw > 89 && Speed > 140 && Heading == 0.;
            UE_LOG(LogTemp,Display,TEXT("DC024 pivot stopped=%d facing=%.3f camera=%.3f"),bBraked,BodyYaw,Heading);
            bControlsOK &= bTurn;
            Send(EKeys::D,false);
            Enter(false);
            TrialTime = 0;
            Send(EKeys::W,true);
            ++SequenceStep;
        }
        break;
    case 3:
        if (TrialTime > .55)
        {
            Send(EKeys::W,false);
            Send(EKeys::S,true);
            ++SequenceStep;
        }
        break;
    case 4:
        if (Current == Reverse)
        {
            Send(EKeys::S,false);
            Send(EKeys::W,true);
            ++SequenceStep;
        }
        break;
    case 5:
        if (Current == Walk)
        {
            UE_LOG(LogTemp,Display,TEXT("DC024 WSW phase before=%.5f resumed=%.5f"),ForwardPhase,Phase);
            bControlsOK &= ForwardPhase > .3 && Phase > ForwardPhase && Phase <= ForwardPhase + .101;
            TrialTime = 0;
            Send(EKeys::R,true);
            Mouse();
            ++SequenceStep;
        }
        break;
    case 6:
        if (Player->WasInputKeyJustPressed(EKeys::R))
        {
            const bool bExact = Feet.Equals(FVector(-165,-47,-7.305), .001) && Heading == 0. && Pitch == -6. && Speed == 0.;
            UE_LOG(LogTemp,Display,TEXT("DC024 held reset=%d"), bExact);
            bControlsOK &= bExact;
            Send(EKeys::R,false);
            Send(EKeys::Tab,true);
            Mouse();
            TrialTime = 0;
            ++SequenceStep;
        }
        break;
    case 7:
        if (Player->WasInputKeyJustPressed(EKeys::Tab))
        {
            const bool bExact = bIndoor && Feet.Equals(FVector(0,3020,0), .001) && Heading == -90. && Pitch == -6. && Speed == 0.;
            UE_LOG(LogTemp,Display,TEXT("DC024 held tab=%d"), bExact);
            bControlsOK &= bExact;
            Send(EKeys::Tab,false);
            Send(EKeys::W,false);
            ++SequenceStep;
        }
        break;
    default:
        bControlsOK &= Heading == -90. && Pitch == -6. && Speed == 0.;
        return true;
    }
    if (Current == Walk) ForwardPhase = Phase;
    return false;
}
