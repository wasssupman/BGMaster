using Unity.Cinemachine;
using UnityEngine;

[ExecuteAlways, RequireComponent(typeof(CinemachineCamera))]
public sealed class PlazaCameraFraming : MonoBehaviour
{
    [SerializeField] Camera output;
    [SerializeField, Min(1f)] float minimumHalfHeight = 10.6f;
    [SerializeField, Min(1f)] float minimumHalfWidth = 17.8f;
    CinemachineCamera plazaView;

    void OnEnable() => plazaView = GetComponent<CinemachineCamera>();

    void Update()
    {
        if (output && output.aspect > 0f)
            plazaView.Lens.OrthographicSize = Mathf.Max(minimumHalfHeight, minimumHalfWidth / output.aspect);
    }
}
