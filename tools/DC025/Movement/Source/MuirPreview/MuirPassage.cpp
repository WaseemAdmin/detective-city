#include "MuirMode.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "UnrealClient.h"

void AMuirMode::Hold(const FKey& Key)
{
    if (Key == Held) return;
    if (Held.IsValid()) Player->InputKey(FInputKeyEventArgs::CreateSimulated(Held, IE_Released, 0.f));
    Held = Key;
    if (Held.IsValid()) Player->InputKey(FInputKeyEventArgs::CreateSimulated(Held, IE_Pressed, 1.f));
}

bool AMuirMode::Reach(bool bX, double Target)
{
    const double Gap = Target - (bX ? Feet.X : Feet.Y);
    // Let the same braking curve as interactive play bring the actor to rest.
    if (FMath::Abs(Gap) <= FMath::Max(4., Speed * Speed / 1340.))
    {
        Hold(FKey());
        return Speed == 0.;
    }
    if (!Held.IsValid() && Speed > 0.) return false;
    const FVector Axis = bX ? FVector(Gap,0,0) : FVector(0,Gap,0);
    const FVector Local = FRotator(0,Heading,0).UnrotateVector(Axis);
    if (FMath::Abs(Local.X) > FMath::Abs(Local.Y)) Hold(Local.X > 0 ? EKeys::W : EKeys::S);
    else Hold(Local.Y > 0 ? EKeys::D : EKeys::A);
    return false;
}

bool AMuirMode::AimAt(double Yaw)
{
    if (!bSent)
    {
        const double Delta = FRotator::NormalizeAxis(Yaw - Heading);
        Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX, IE_Axis,
            float(Delta / (.01 * Sensitivity)), 1));
        bSent = true;
    }
    return Elapsed > .45 && FMath::Abs(FRotator::NormalizeAxis(Yaw - Heading)) < .01;
}

bool AMuirMode::Inspect(bool bExpected)
{
    if (!bSent)
    {
        Hold(EKeys::F);
        bSent = true;
    }
    if (Player->WasInputKeyJustPressed(EKeys::F))
    {
        Hold(FKey());
        UE_LOG(LogTemp,Display,TEXT("DC025 F step=%d range=%.2f inspecting=%d"),Step,
            FVector::Dist2D(Feet,FVector(405,620,96)),bInspect);
    }
    return !Held.IsValid() && bExpected == bInspect && Elapsed > (bExpected ? 1.35 : .5);
}

void AMuirMode::CheckRoute(float Dt)
{
    const FVector Previous = Feet;
    Elapsed += Dt;
    RouteTime += Dt;
    if (Step > 0) ReadControls(Dt);
    Record(Dt);
    if (Elapsed > 8. || RouteTime > 65. || FVector::Dist2D(Previous,Feet) > 142.*Dt + .01)
    {
        FinishChecks(false);
        return;
    }
    switch (Step)
    {
    case 0:
        if (Elapsed >= 3.)
        {
            if (!GetWorld()->GetMapName().EndsWith(TEXT("SutherlandPassage"))) FinishChecks(false);
            else Advance(TEXT("Street"));
        }
        break;
    case 1: if (Inspect(false)) Advance(); break;
    case 2: if (Reach(true,50)) Advance(); break;
    case 3: if (AimAt(90)) Advance(); break;
    case 4: if (Reach(false,340)) Advance(); break;
    case 5: if (AimAt(70)) Advance(TEXT("Entry")); break;
    case 6: if (AimAt(90)) Advance(); break;
    case 7: case 10: case 13: if (Reach(false,385)) Advance(); break;
    case 8: if (Reach(true,160)) Advance(); break;
    case 9: case 12:
        Hold(EKeys::W);
        if (bBlocked && !Obstacle.IsNone())
        {
            const bool bHigh = Step == 9;
            const double TargetX = bHigh ? 160. : -60.;
            if (FMath::Abs(Feet.X - TargetX) > 6. || FMath::Abs(Feet.Y - 446.) > 3. || Obstacle == FirstJamb)
            {
                FinishChecks(false);
                return;
            }
            FirstJamb = Obstacle;
            Advance(bHigh ? TEXT("JambHigh") : TEXT("JambLow"));
        }
        break;
    case 11: if (Reach(true,-60)) Advance(); break;
    case 14: case 23: if (Reach(true,50)) Advance(); break;
    case 15: if (Reach(false,515)) Advance(TEXT("Threshold")); break;
    case 16: if (Reach(false,830)) Advance(TEXT("Workshop")); break;
    case 17: if (Reach(true,405)) Advance(); break;
    case 18: if (AimAt(-90)) Advance(); break;
    case 19: if (Reach(false,770)) Advance(TEXT("Bench")); break;
    case 20: if (Inspect(true)) Advance(TEXT("Watch")); break;
    case 21: if (Inspect(false)) Advance(); break;
    case 22: if (Reach(false,830)) Advance(); break;
    case 24: if (Reach(false,515)) Advance(TEXT("Exit")); break;
    case 25: if (Reach(false,-47)) Advance(TEXT("Return")); break;
    default:
        if (Elapsed > .8 && !FScreenshotRequest::IsScreenshotRequested())
            FinishChecks(Feet.Y < 0 && !bInspect && Speed == 0.);
    }
}
