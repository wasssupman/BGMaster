using UnityEngine;

// The one battle camera every BGMaster battle scene uses (user default 2026-11-25, taken from the
// Street Festival scene camera): perspective, vertical FOV 27, 48 deg down, centred on the arena.
// The battle-area size is set per theme (user, 2026-11-27). Position is the camera for the reference area
// (29 x 12 m); for another size the camera keeps its angle and field of view and moves along its view line, by the
// larger of the width and depth ratios, so the area fills the frame the same way (PositionFor, ApplyTo(.., arena)).
// ThemeSceneBuilder builds new scenes with it; the editor bridge command `camdefaults` applies it to the
// existing battle scenes (Main Camera + its Cinemachine camera). Blender's CAM_Battle mirrors it
// (Unity (x, y, z) = Blender (x, z, -y)).
public static class BattleCameraDefaults
{
    public static readonly Vector3 Position = new Vector3(0f, 26f, 23.2f);
    public static readonly Quaternion Rotation = new Quaternion(0f, 0.9135455f, -0.406736642f, 0f);   // euler (48, 180, 0)
    public const float FieldOfView = 27f;      // vertical, degrees
    public const float NearClip = 0.1f;
    public const float FarClip = 200f;
    public static readonly Vector2 ReferenceArena = new Vector2(29f, 12f);   // metres, width x depth

    // 1 for the reference area; the camera distance and every framing length scale by this
    public static float ScaleFor(Vector2 arena) =>
        Mathf.Max(arena.x / ReferenceArena.x, arena.y / ReferenceArena.y);

    public static Vector3 PositionFor(Vector2 arena) => Position * ScaleFor(arena);

    public static void ApplyTo(Camera cam, Vector2 arena)
    {
        ApplyTo(cam);
        cam.transform.position = PositionFor(arena);
    }

    public static void ApplyTo(Unity.Cinemachine.CinemachineCamera vcam, Vector2 arena)
    {
        ApplyTo(vcam);
        vcam.transform.position = PositionFor(arena);
    }

    public static void ApplyTo(Camera cam)
    {
        cam.orthographic = false;
        cam.fieldOfView = FieldOfView;
        cam.nearClipPlane = NearClip;
        cam.farClipPlane = FarClip;
        cam.transform.SetPositionAndRotation(Position, Rotation);
    }

    public static void ApplyTo(Unity.Cinemachine.CinemachineCamera vcam)
    {
        vcam.transform.SetPositionAndRotation(Position, Rotation);
        var lens = vcam.Lens;
        lens.FieldOfView = FieldOfView;
        lens.NearClipPlane = NearClip;
        lens.FarClipPlane = FarClip;
        vcam.Lens = lens;
    }
}
