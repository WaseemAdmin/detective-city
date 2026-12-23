using UnityEngine;
using static DetectiveCity.BellTailorCloth;

namespace DetectiveCity
{
    // Fit resident facial details to the sampled face. Grid offsets are in mm.
    internal sealed class BellTailorPortrait
    {
        const int Half = 21;
        readonly float[,] depths = new float[2*Half+1,2*Half+1];
        readonly Vector3 origin;
        readonly BellOutfit role;
        readonly BoneWeight pin;
        readonly int hair;
        readonly float width;

        internal BellTailorPortrait(Mesh portrait, Vector3 crown, int head, BellOutfit outfit)
        {
            role = outfit;
            pin = new BoneWeight { boneIndex0 = head, weight0 = 1 };
            hair = role switch {
                BellOutfit.Constable => Raven, BellOutfit.Seller => Pewter,
                BellOutfit.Courier => Auburn, _ => Chestnut
            };
            width = role switch {
                BellOutfit.Constable => 1.09f, BellOutfit.Seller => 1.12f,
                BellOutfit.Customer => .91f, BellOutfit.Clerk => .95f, _ => 1
            };
            var points = portrait.vertices;
            var weights = portrait.boneWeights;
            Vector3 nose = crown;
            for (int i = 0; i < points.Length; i++)
                if (weights[i].boneIndex0 == head && points[i].z > nose.z)
                    nose = points[i];
            origin = new Vector3(crown.x, nose.y-.010f, crown.z);
            for (int i = 0; i < points.Length; i++)
            {
                if (weights[i].boneIndex0 != head) continue;
                Vector3 d = (points[i]-origin)*1000;
                Shape(ref d);
                points[i] = origin + d*.001f;
                if (role == BellOutfit.Detective) continue;
                int x = Half + Mathf.RoundToInt(d.x/4);
                int y = Half + Mathf.RoundToInt(d.y/4);
                if (x >= 0 && y >= 0 && x <= 2*Half && y <= 2*Half)
                    depths[x,y] = Mathf.Max(depths[x,y],d.z);
            }
            portrait.vertices = points;
            portrait.RecalculateNormals();
            portrait.RecalculateTangents();
            portrait.RecalculateBounds();
        }

        void Shape(ref Vector3 d)
        {
            float x = Mathf.Abs(d.x);
            float jaw = Mathf.Clamp01(1-Mathf.Abs(d.y+39)/43);
            float cheek = Mathf.Clamp01(1-Mathf.Abs(d.y-3)/42);
            float mask = Mathf.SmoothStep(0,1,Mathf.InverseLerp(-12,57,d.z));
            float profile = role switch {
                BellOutfit.Detective => -.075f, BellOutfit.Clerk => -.11f,
                BellOutfit.Seller => .08f, BellOutfit.Bookseller => -.065f, _ => .025f
            };
            d.x *= 1 + (width-1)*Mathf.Clamp01((87-d.y)/55) + profile*jaw*mask;
            d.z += mask * (cheek * (role == BellOutfit.Detective ? 6 : -2) *
                Mathf.Clamp01(1-x/18) + jaw * (role == BellOutfit.Constable ? 6 : -1));
            // Lower the inner brow and tighten one corner of the mouth.
            float intent = role == BellOutfit.Detective ? 1 : role == BellOutfit.Seller ? -.6f : .28f;
            d.y -= intent*mask*3.6f*Mathf.Clamp01(1-Mathf.Abs(d.y-51)/16)*Mathf.Clamp01(1-x/34);
            d.y += intent*mask*2.8f*Mathf.Clamp01(1-Mathf.Abs(d.y+27)/12)*Mathf.Clamp01(1-Mathf.Abs(d.x-24)/14);
        }

        Vector3 Face(float x, float y, float relief)
        {
            x *= width;
            int cx = Mathf.Clamp(Half + Mathf.RoundToInt(x/4),2,2*Half-2);
            int cy = Mathf.Clamp(Half + Mathf.RoundToInt(y/4),2,2*Half-2);
            float sum = 0, total = 0;
            for (int j = cy-2; j <= cy+2; j++)
            for (int i = cx-2; i <= cx+2; i++)
            {
                if (depths[i,j] < 8) continue;
                float dx = (i-Half)*4-x, dy = (j-Half)*4-y;
                float weight = 1/(3+dx*dx+dy*dy);
                sum += depths[i,j]*weight;
                total += weight;
            }
            float z = total > 0 ? sum/total : 80-Mathf.Abs(x)*.63f;
            return origin + new Vector3(x,y,z+relief)*.001f;
        }

        internal void Trim(BellTailorCloth cloth)
        {
            // The detective's original UVs already carry brows, stubble and short hair.
            if (role == BellOutfit.Detective) return;
            bool officer = role == BellOutfit.Constable;
            bool seller = role == BellOutfit.Seller;
            for (int side = -1; side <= 1; side += 2)
            {
                Vector3 At(float x,float y,float z) => Face(x*side,y,z);
                const float brow = 53;
                cloth.Cord(hair,pin,Vector3.forward,new[] {
                    At(11,brow,0), At(21,brow+3,1), At(32,56,1), At(43,54,0), At(49,49,-1)
                },new[] {.001f,.004f,.0038f,.0028f,.0004f});
                if (role == BellOutfit.Clerk || role == BellOutfit.Customer) Spectacles(cloth,side);
                if (role == BellOutfit.Bookseller || role == BellOutfit.Customer) continue;
                float tip = officer ? -32 : -23;
                const int locks = 4;
                for (int i = 0; i < locks; i++)
                {
                    float k = i/(float)(locks-1);
                    float y = -7 - k*(officer ? 16 : 11);
                    cloth.Cord(hair, pin, Vector3.forward, new[] {
                        At(1,y+2,0), At(9,y,3), At(19,y-3,5), At(29,y-6,6),
                        At(37,tip-5*k,8), At(43+3*k,tip+3-7*k,10)
                    },new[] {.001f,.0032f,.004f,.0034f,.0021f,.00025f});
                }
                if (seller || officer)
                    for (int j = 0; j < 5; j++)
                    {
                        float x = 54+j*1.5f;
                        cloth.Cord(hair,pin,Vector3.forward,new[] {
                            At(x,52,-2), At(x,32,1), At(x-1,14,1), At(x-4,-6-j,1),
                            At(x-10,(seller ? -40 : -21)-j,0)
                        },new[] {.002f,.004f,.005f,.004f,.0005f});
                    }
                if (seller)
                    for (int j = 0; j < 27; j++)
                    {
                        float t = j/2.8f;
                        float x = 1.1f+t*4.55f;
                        cloth.Cord(j%7 == 0 ? Chestnut : Pewter,pin,Vector3.forward,new[] {
                            At(x,-37+t,-1), At(x,-46+t,4), At(x*.92f,-59+t,6),
                            At(x*.79f,-59+t,4) - Vector3.up*(.021f-t*.0014f+.004f*Mathf.Sin(j*7))
                        },new[] {.0015f,.0032f,.0031f,.00025f});
                    }
            }
            if (role == BellOutfit.Customer || role == BellOutfit.Clerk)
                cloth.Cord(Brass,pin,Vector3.up,new[] { Face(-30,35,19)+Vector3.right*.018f,
                    Face(0,40,8),Face(30,35,19)-Vector3.right*.018f },
                    new[] {.0014f,.0016f,.0014f});
        }

        void Spectacles(BellTailorCloth cloth,int side)
        {
            var path = new Vector3[21];
            var radius = new float[path.Length];
            var centre = Face(side*30,35,19);
            for (int i = 0; i < path.Length; i++)
            {
                float a = i*Mathf.PI/10;
                path[i] = centre + new Vector3(.018f*Mathf.Cos(a),.015f*Mathf.Sin(a),0);
                radius[i] = .0014f;
            }
            cloth.Cord(Brass,pin,Vector3.forward,path,radius,4);
            cloth.Cord(Brass,pin,Vector3.up,new[] { centre + Vector3.right*(side*.018f),
                origin + new Vector3(side*.067f,.037f,.042f),origin + new Vector3(side*.072f,.025f,0) },
                new[] {.0015f,.0013f,.0012f},4);
        }
    }
}
