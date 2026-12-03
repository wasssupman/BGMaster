using UnityEngine;

namespace Somnia.Features.Map
{
    /// <summary>
    /// Root of a theme prefab. The floor is authored against the full board, with cell (0,0) at the prefab origin.
    /// A compact board uses the same art at scale 1, centered on its playable cells.
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class MapTheme : MonoBehaviour
    {
        public const float DefaultGroundY = -.19f;

        [SerializeField] private string themeKey = "";
        [SerializeField, Min(1)] private int boardWidth = 29;
        [SerializeField, Min(1)] private int boardHeight = 12;
        [Tooltip("A smaller playable width supported by the same background. Zero uses only the full board width.")]
        [SerializeField, Min(0)] private int compactBoardWidth;
        [Tooltip("바닥 높이: 화면비 가이드를 그리는 높이이고, 빌보드가 서면 이 아래로 내려가지 않는지 검사하는 기준이다.")]
        [SerializeField] private float groundY = DefaultGroundY;
        [SerializeField] private GameObject boardWideSpawnScenery;

        public string ThemeKey => themeKey;
        public int BoardWidth => boardWidth;
        public int BoardHeight => boardHeight;
        public float GroundY => groundY;

        public bool SupportsBoard(int width, int height) => height == BoardHeight &&
            (width == BoardWidth || (compactBoardWidth > 0 && compactBoardWidth < BoardWidth && width == compactBoardWidth));

        public Vector3 BackgroundOffset(int width) => new Vector3((width - BoardWidth) * .5f, 0f, 0f);

        public void SetBoardWideSpawnSceneryVisible(bool visible)
        {
            if (boardWideSpawnScenery != null) boardWideSpawnScenery.SetActive(visible);
        }
    }
}
