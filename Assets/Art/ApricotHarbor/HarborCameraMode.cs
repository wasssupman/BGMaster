using Unity.Cinemachine;
using UnityEngine;
using UnityEngine.InputSystem;

[RequireComponent(typeof(CinemachineBrain), typeof(HarborOrbitCamera))]
public sealed class HarborCameraMode : MonoBehaviour
{
    CinemachineBrain brain;
    HarborOrbitCamera orbit;

    void Awake()
    {
        brain = GetComponent<CinemachineBrain>();
        orbit = GetComponent<HarborOrbitCamera>();
    }

    void Update()
    {
        if (Keyboard.current == null || !Keyboard.current.tabKey.wasPressedThisFrame) return;
        SetFreeView(brain.enabled);
    }

    public void SetFreeView(bool free)
    {
        brain.enabled = !free;
        orbit.enabled = free;
    }
}
