using UnityEngine;
using UnityEngine.InputSystem;

[RequireComponent(typeof(Camera))]
public sealed class HarborOrbitCamera : MonoBehaviour
{
    public Vector3 focus = new Vector3(0f, 2.5f, 0f);
    private Camera view;
    private Vector3 initialPosition;
    private Quaternion initialRotation;
    private float initialSize;
    private float initialFieldOfView;

    void Awake()
    {
        view = GetComponent<Camera>();
        initialPosition = transform.position;
        initialRotation = transform.rotation;
        initialSize = view.orthographicSize;
        initialFieldOfView = view.fieldOfView;
    }

    void LateUpdate()
    {
        if (Keyboard.current != null && Keyboard.current.rKey.wasPressedThisFrame)
        {
            transform.SetPositionAndRotation(initialPosition, initialRotation);
            view.orthographicSize = initialSize;
            view.fieldOfView = initialFieldOfView;
            return;
        }
        var mouse = Mouse.current;
        if (mouse == null) return;
        if (mouse.leftButton.isPressed)
        {
            Vector2 drag = mouse.delta.ReadValue();
            transform.RotateAround(focus, Vector3.up, drag.x * 0.22f);
            float pitch = Mathf.Asin(-transform.forward.y) * Mathf.Rad2Deg;
            float next = Mathf.Clamp(pitch - drag.y * 0.17f, -14f, 76f);
            transform.RotateAround(focus, transform.right, next - pitch);
        }
        float wheel = mouse.scroll.ReadValue().y;
        if (Mathf.Abs(wheel) > 0.001f)
        {
            float factor = Mathf.Exp(-wheel * 0.0015f);
            if (view.orthographic)
                view.orthographicSize = Mathf.Clamp(view.orthographicSize * factor, 3.2f, 28f);
            else
                view.fieldOfView = Mathf.Clamp(view.fieldOfView * factor, 22f, 80f);
        }
    }
}
