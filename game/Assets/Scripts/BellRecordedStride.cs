using System;
using System.IO;
using UnityEngine;

namespace DetectiveCity
{
    // ACCAD Male1 B3 / C03. Each sample holds thirteen measured segment
    // directions, pelvis sway and sole clearance in the direction of travel.
    internal sealed class BellRecordedStride
    {
        const int Channels = 41;
        readonly Cycle walk, run;
        readonly Transform model, hips, spine, neck, leftHip, rightHip, leftShoulder, rightShoulder;
        readonly Transform[] joints;
        readonly Quaternion[] neutral;
        readonly Limb left, right;
        readonly Vector3 idleHips;
        float phase;

        internal BellRecordedStride(Transform actor, Transform[] bones, TextAsset data)
        {
            using var reader = new BinaryReader(new MemoryStream(data.bytes,false));
            walk = new Cycle(reader,34);
            run = new Cycle(reader,19);
            if (reader.BaseStream.Position != reader.BaseStream.Length)
                throw new InvalidDataException("Unexpected trailing stride data.");
            model = actor;
            Transform Joint(string id) => Array.Find(bones, joint => joint.name == id);
            hips = Joint("Hips");
            idleHips = hips.localPosition;
            spine = Joint("Spine02");
            neck = Joint("neck");
            leftHip = Joint("LeftUpLeg");
            rightHip = Joint("RightUpLeg");
            leftShoulder = Joint("LeftArm");
            rightShoulder = Joint("RightArm");
            left = new Limb("Left", Joint);
            right = new Limb("Right", Joint);
            // Keep the wrist and all finger curls sampled by StreetHand. Use
            // the relaxed basis for twist on segments driven by positions.
            joints = Array.FindAll(bones, b => !b.name.Contains("Hand"));
            neutral = Array.ConvertAll(joints, b => b.localRotation);
            Debug.Log($"BELL ACCAD B3/C03, 30 Hz. Walk {walk.Metres:F3} m, run {run.Metres:F3} m");
        }

        internal void Sample(float distance,float weight,float jog)
        {
            if (weight < .001f) return;
            // Same left-foot lead in both takes. Only actual travel advances
            // phase, so steering into a blocked cart never marches in place.
            phase = Mathf.Repeat(phase + distance/Mathf.Lerp(walk.Metres,run.Metres,jog),1);
            walk.Seek(phase);
            run.Seek(phase);
            for (int i = 0; i < joints.Length; i++)
                joints[i].localRotation = Quaternion.Slerp(joints[i].localRotation,neutral[i],weight);
            hips.localPosition = Vector3.Lerp(hips.localPosition,idleHips,weight);
            hips.position += model.right * (Value(39,jog)*weight);
            Align(hips,rightHip.position-leftHip.position,0,weight,jog);
            Align(spine,neck.position-hips.position,1,weight,jog);
            Align(spine,rightShoulder.position-leftShoulder.position,2,weight,jog);
            left.Pose(this,3,weight,jog);
            right.Pose(this,8,weight,jog);
            float gap = model.position.y - .017f + Value(40,jog) - Mathf.Min(left.Sole,right.Sole);
            hips.position += Vector3.up*(gap*weight);
        }

        float Value(int channel,float jog) => Mathf.Lerp(walk[channel],run[channel],jog);

        void Align(Transform joint,Vector3 current,int index,float weight,float jog)
        {
            int i = 3*index;
            var target = model.TransformDirection(Value(i,jog),Value(i+1,jog),Value(i+2,jog));
            var delta = Quaternion.FromToRotation(current,target);
            joint.rotation = Quaternion.Slerp(Quaternion.identity,delta,weight)*joint.rotation;
        }

        sealed class Limb
        {
            readonly Transform thigh, knee, ankle, toe, arm, elbow, wrist;
            internal float Sole => Mathf.Min(ankle.position.y-.131f,toe.position.y-.045f);

            internal Limb(string prefix,Func<string,Transform> joint)
            {
                thigh = joint(prefix+"UpLeg");
                knee = joint(prefix+"Leg");
                ankle = joint(prefix+"Foot");
                toe = joint(prefix+"ToeBase");
                arm = joint(prefix+"Arm");
                elbow = joint(prefix+"ForeArm");
                wrist = joint(prefix+"Hand");
            }

            internal void Pose(BellRecordedStride take,int index,float weight,float jog)
            {
                take.Align(thigh,knee.position-thigh.position,index,weight,jog);
                take.Align(knee,ankle.position-knee.position,index+1,weight,jog);
                take.Align(ankle,toe.position-ankle.position,index+2,weight,jog);
                take.Align(arm,elbow.position-arm.position,index+3,weight,jog);
                take.Align(elbow,wrist.position-elbow.position,index+4,weight,jog);
            }
        }

        sealed class Cycle
        {
            readonly float[] data;
            readonly int frames;
            internal readonly float Metres;
            int a,b;
            float t;

            internal Cycle(BinaryReader reader,int count)
            {
                frames = count;
                float recordedCount = reader.ReadSingle();
                Metres = reader.ReadSingle();
                if (recordedCount != count || !(Metres > 1 && Metres < 4))
                    throw new InvalidDataException("Invalid ACCAD stride header.");
                data = new float[frames*Channels];
                for (int i=0; i<data.Length; i++) data[i] = reader.ReadSingle();
            }

            internal void Seek(float position)
            {
                float frame = position*frames;
                int current = Mathf.FloorToInt(frame);
                a = current%frames*Channels;
                b = (current+1)%frames*Channels;
                t = frame-current;
            }

            internal float this[int channel] => Mathf.Lerp(data[a+channel],data[b+channel],t);
        }
    }
}
