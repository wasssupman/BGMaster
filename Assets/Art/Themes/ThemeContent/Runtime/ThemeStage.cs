using System;
using UnityEngine;
using UnityEngine.Playables;

namespace Somnia.Features.Map.ThemeContent
{
    /// <summary>
    /// Staging of a map theme (BGMaster docs/theme-staging.md). Optional sibling of <see cref="Somnia.Features.Map.MapTheme"/>
    /// on the theme root.
    ///  * Entrance: a Timeline played during the battle countdown. The theme is saved in the entrance's END pose, so with no
    ///    host call (map editor, fill test, a game without the hook) the theme simply stands as it does after the entrance.
    ///  * Ambience: an optional Timeline looped from the moment the theme appears.
    /// The host passes the time left until the battle starts (<see cref="SetCountdownRemaining"/>), every tick if it likes:
    /// more than the entrance length holds the first frame, 0 or less is the end pose, anything between plays from
    /// (length - remaining). The call is idempotent and only re-seeks when the director drifts by more than
    /// <see cref="ResyncSeconds"/>. The entrance runs on unscaled time. Once it ends the director is stopped: the saved
    /// pose already is the end pose, so a finished entrance costs nothing per frame.
    /// Loops that should wait for the entrance read the global shader float <c>_ThemeStageSettledTime</c> (in
    /// Time.timeSinceLevelLoad, like _Time.y) or <see cref="ThemeMotion.afterEntrance"/>. Only the owner writes that
    /// global: the stage that last received <see cref="SetCountdownRemaining"/> or <see cref="CompleteEntrance"/> (the
    /// game shows a new theme before it removes the old one, so a leaving theme must not reset the new one's value).
    /// One instance plays its entrance once: after Done the host's calls do not replay it (the game makes a new instance
    /// per match), but they still make this stage the owner and restore its settled time (a display rolled back to this
    /// theme); tools that replay use <see cref="ResetEntrance"/>.
    /// With a host, only the host ends the entrance (a remaining time of 0 or less): when local playback reaches the end
    /// first (network lag), the stage holds the last frame and waits, so a later call can still correct it. Only the
    /// authoring preview (no host) ends on its own.
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class ThemeStage : MonoBehaviour
    {
        public const double ResyncSeconds = .15;
        public const float NotSettled = 1e9f;
        public static readonly int SettledTimeId = Shader.PropertyToID("_ThemeStageSettledTime");

        public enum Phase { Rest, Waiting, Entering, Done }

        [Tooltip("Countdown entrance Timeline. Below this root, Play On Awake off. Its last frame equals the saved pose.")]
        [SerializeField] private PlayableDirector entrance;
        [Tooltip("Optional ambience Timeline, looped from the moment the theme appears.")]
        [SerializeField] private PlayableDirector ambience;
        [Tooltip("Without a host (authoring previews), run the entrance once on Start as if a countdown of its length began.")]
        [SerializeField] private bool previewEntranceOnStart;

        /// <summary>Rest: saved end pose, no entrance asked for. Waiting: first frame. Entering: playing. Done: end pose.</summary>
        public Phase Current { get; private set; } = Phase.Rest;
        public PlayableDirector Entrance => entrance;
        public PlayableDirector Ambience => ambience;
        public bool HasEntrance => entrance != null && entrance.playableAsset != null;
        public double EntranceLength => HasEntrance ? entrance.duration : 0;
        /// <summary>True when nothing of the entrance is pending (Rest or Done).</summary>
        public bool Settled => Current == Phase.Rest || Current == Phase.Done;
        /// <summary>Time.timeSinceLevelLoad when the theme settled (came up without an entrance, or the entrance ended).</summary>
        public float SettledAt { get; private set; } = -1e4f;
        public event Action EntranceSettled;
        /// <summary>Authoring previews only; a theme exported to the game must have it off (ThemeContentRules).</summary>
        public bool PreviewEntranceOnStart => previewEntranceOnStart;

        private static ThemeStage owner;
        private double previewStart = -1;
        private bool hostDriven;

        private void Awake()
        {
            if (entrance != null)
            {
                entrance.playOnAwake = false;
                entrance.timeUpdateMode = DirectorUpdateMode.UnscaledGameTime;
                entrance.extrapolationMode = DirectorWrapMode.Hold;
            }
        }

        private void Start()
        {
            if (ambience != null && ambience.playableAsset != null)
            {
                ambience.extrapolationMode = DirectorWrapMode.Loop;
                ambience.Play();
            }
            if (previewEntranceOnStart && Current == Phase.Rest && HasEntrance)
                previewStart = Time.unscaledTimeAsDouble;
        }

        private void Update()
        {
            if (previewStart >= 0 && !hostDriven)
            {
                double remaining = EntranceLength - (Time.unscaledTimeAsDouble - previewStart);
                Drive(remaining);
                if (remaining <= 0) previewStart = -1;
            }
            else if (Current == Phase.Entering && !hostDriven && entrance.time >= EntranceLength - 1e-4)
            {
                CompleteEntrance();   // no host: the entrance ends on its own; with a host it holds the last frame
            }
        }

        /// <summary>
        /// Time left until the battle starts, in seconds. Infinity (countdown not started yet) and anything longer than
        /// the entrance hold the first frame; 0 or less shows the end pose.
        /// </summary>
        public void SetCountdownRemaining(double remaining)
        {
            hostDriven = true;
            previewStart = -1;
            Drive(remaining);
        }

        private void Drive(double remaining)
        {
            owner = this;
            if (Current == Phase.Done)
            {
                // one entrance per instance; a call after it (a rolled-back display) reclaims the global settled time
                Shader.SetGlobalFloat(SettledTimeId, SettledAt);
                return;
            }
            if (!HasEntrance) { Settle(); return; }
            double length = EntranceLength;
            if (double.IsNaN(remaining) || remaining >= length) { HoldFirstFrame(); return; }
            if (remaining <= 0) { CompleteEntrance(); return; }
            double t = length - remaining;
            if (Current != Phase.Entering)
            {
                entrance.extrapolationMode = DirectorWrapMode.Hold;
                entrance.time = t;
                entrance.Play();
                entrance.Evaluate();
                Unsettle(Phase.Entering);
                return;
            }
            if (Math.Abs(entrance.time - t) > ResyncSeconds) entrance.time = t;
        }

        /// <summary>Show the end pose and stop the entrance (joining a battle already running, tests).</summary>
        public void CompleteEntrance()
        {
            owner = this;
            if (Current == Phase.Done) { Shader.SetGlobalFloat(SettledTimeId, SettledAt); return; }
            if (HasEntrance && Current != Phase.Rest && Current != Phase.Done)
            {
                entrance.time = EntranceLength;
                entrance.Evaluate();
                entrance.Stop();
            }
            Settle();
        }

        /// <summary>Tools only: back to Rest (saved end pose) so the entrance can be asked for again.</summary>
        public void ResetEntrance()
        {
            if (HasEntrance) entrance.Stop();
            previewStart = -1;
            hostDriven = false;
            Current = Phase.Rest;
            if (owner == this) Shader.SetGlobalFloat(SettledTimeId, SettledAt = -1e4f);
        }

        /// <summary>Authoring captures: pose the entrance at time t (seconds from its start) without playing it.</summary>
        public void PoseEntrance(double t)
        {
            if (!HasEntrance) return;
            entrance.time = Math.Max(0, Math.Min(t, EntranceLength));
            entrance.Evaluate();
        }

        private void HoldFirstFrame()
        {
            if (Current == Phase.Waiting) return;
            entrance.extrapolationMode = DirectorWrapMode.Hold;
            if (entrance.state == PlayState.Playing) entrance.Pause();
            entrance.time = 0;
            entrance.Evaluate();
            Unsettle(Phase.Waiting);
        }

        private void Unsettle(Phase phase)
        {
            Current = phase;
            if (owner == this) Shader.SetGlobalFloat(SettledTimeId, NotSettled);
        }

        private void Settle()
        {
            if (Current == Phase.Done) return;
            bool wasPending = Current == Phase.Waiting || Current == Phase.Entering;
            Current = Phase.Done;
            if (wasPending) SettledAt = Time.timeSinceLevelLoad;
            if (owner == this) Shader.SetGlobalFloat(SettledTimeId, SettledAt);
            EntranceSettled?.Invoke();
        }

        private void OnDestroy()
        {
            // only the owner gives the global back (settled); a leaving older theme leaves the new one's value alone
            if (owner != this) return;
            owner = null;
            Shader.SetGlobalFloat(SettledTimeId, -1e4f);
        }
    }
}
