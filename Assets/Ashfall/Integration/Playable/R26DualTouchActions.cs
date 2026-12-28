#if UNITY_6000_0_OR_NEWER
using Ashfall.Modules.Player;
using UnityEngine.InputSystem;

namespace Ashfall.Integration.Playable
{
    // The OpenXR Touch profiles map secondaryButton to left /input/y/click and right /input/b/click.
    // Keep Unity XR's feature values on controllers without these Input System bindings.
    sealed class R26DualTouchActions : System.IDisposable
    {
        readonly InputActionMap map=new InputActionMap("Ashfall sidearms");
        readonly InputAction y,b,leftTrigger,rightTrigger,leftGrip,rightGrip;
        internal R26DualTouchActions()
        {
            y=Bind("Y","LeftHand","secondaryButton",InputActionType.Button);
            b=Bind("B","RightHand","secondaryButton",InputActionType.Button);
            leftTrigger=Bind("Left trigger","LeftHand","trigger");
            rightTrigger=Bind("Right trigger","RightHand","trigger");
            leftGrip=Bind("Left grip","LeftHand","grip");
            rightGrip=Bind("Right grip","RightHand","grip");
            map.Enable();
        }
        InputAction Bind(string name,string hand,string control,InputActionType type=InputActionType.Value)
        {
            return map.AddAction(name,type,"<XRController>{"+hand+"}/"+control);
        }
        internal string YSource {get{return y.activeControl==null?"XR.CommonUsages.secondaryButton":y.activeControl.path;}}
        static float Axis(InputAction action,float fallback){return UnityEngine.Mathf.Max(fallback,action.ReadValue<float>());}
        internal void Read(ref HandSample left,ref HandSample right)
        {
            left.Secondary|=y.IsPressed();right.Secondary|=b.IsPressed();
            left.Trigger=Axis(leftTrigger,left.Trigger);right.Trigger=Axis(rightTrigger,right.Trigger);
            left.Grip=Axis(leftGrip,left.Grip);right.Grip=Axis(rightGrip,right.Grip);
        }
        public void Dispose(){map.Dispose();}
    }
}
#endif
