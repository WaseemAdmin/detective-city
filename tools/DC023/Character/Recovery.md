# Daniel recovery • UE 5.9

**Hold all service actions.** The original process exited during Epic authentication. No evidence proves that the rig payload stayed local. Desktop must reconcile the previous attempt with the owner and Epic through authorized channels. Keep the saved package, private log and request markers intact. Never share raw logs, authentication links or codes. Keep the first-run scripts `stage.py` and `daniel.py` inactive.

## Offline check

From the project repository in PowerShell, run only the following diagnostic.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/ThirdParty/Python3/3.13/Win64/python.exe' -B tools/DC023/Character/reconcile.py
```

`inspect()` verifies the original project descriptor, Daniel package, invocation marker and private log. `markers()` reports only fixed event labels and line numbers. Exit 0 confirms the evidence snapshot. Exit 2 means the snapshot needs fresh inspection. Both retain the hold.

The original log records save at 2881, rig invocation at 2932, device continuation at 2975 and six pending messages ending at 3063. It contains no successful rig save. `AutoRig.started` records client intent. No texture marker or optimized blueprint was present.

In the installed MetaHumanSDK cloud source, `MetaHumanARServiceRequest.cpp` lines 209–219 and 230–239 distinguish cache reuse from a POST carrying the payload. `MetaHumanServiceRequest.cpp` lines 356–360 dispatch the request. Lines 391–417 separate completion, acceptance for processing and denial. Lines 425–440 initiate authentication after denial and can automatically resend after sign-in. A login prompt alone proves neither remote acceptance nor the absence of an earlier transmission.

## Visible inspection only after Desktop coordination

Open the existing project once, without script arguments or an unattended session.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' 'C:/Hackathon/DC023/Stage/DanielStage.uproject' -NoLiveCoding -nop4 -NoAnalytics
```

In Content Drawer navigate to Content → Characters → Daniel. Inspect the existing MetaHuman Character and its rig state. Decline to proceed on login, terms, project changes or any request to submit. Leave the original package unchanged. Do not select a service action to test sign-in.

## Recovery checkpoints after separate authorization

1. If submission status remains unknown, stop. A confirmed accepted job requires reconciliation of its existing result. Require positive evidence of no previous submission and explicit Desktop coordination before any retry. A denied response alone cannot prove zero transmission.
2. Only if cleared, preserve a private snapshot first. The Creator toolbar action is **Create Full Rig**. Keep the editor visible. Only the owner handles a fresh official login. Never click the action a second time after login. Stop at any new terms or cost.
3. Confirm **Joints and Blend Shapes**, save, and verify on reopen. Only a verified rig and separate clearance for the missing texture step permit **Download Texture Sources**. Save and verify high-resolution sources. A marker or completed progress bar alone cannot prove a successful save.
4. With both requirements verified, inspect for existing output before **Assembly → UE Optimized → High → Assemble**. Keep the name Daniel. Check the saved blueprint, skeletal body, face, groom and bindings on reopen. Only then prepare the private rest handoff for garment fitting.

On any interruption, retain all evidence and inspect saved state first. Never clear a marker, replay a service request, or infer completion from a missing dialog. These checkpoints describe future actions and have not been executed.
