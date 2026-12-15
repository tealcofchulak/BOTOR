// BOTOR Toolkit unlock helper.
//
// Small assembly placed next to the patched EditorFramework.dll. The patched
// FileAccess.IsBuildExternal getter and FileAccess.HasDeveloperPermissions() call into it.
//
// Behaviour follows the edits documented by Siegfre in "BG3 Toolkit Unlocked" 0.2.0
// (Nexus Mods BG3 mod 12021, "DIY - Code Changes"): the Toolkit is treated as a developer
// build everywhere except for a few callers that must keep seeing the retail behaviour so
// that configuration paths and resource importing keep working. The caller is the first
// stack frame outside EditorFramework.
using System;
using System.Diagnostics;
using System.Reflection;

namespace BotorToolkitUnlock
{
    public static class Caller
    {
        // Callers (type or method name) that must still see an "external" (retail) build.
        static readonly string[] ExternalForCallers = { "Config" };

        // Callers that must NOT get developer permissions (resource import paths).
        static readonly string[] NoDevForMethods =
            { "AddToTreeView", "ValidateSourceDataPath", "BtnAddSoundClick", "BtnAddModelClick" };
        static readonly string[] NoDevForClasses =
            { "EoCPlugin.LevelPlugin", "SceneSettingsViewModel", "LODSettingsModel" };

        static void Find(out string className, out string methodName)
        {
            className = "Unknown";
            methodName = "Unknown";
            Assembly self = typeof(Caller).Assembly;
            StackTrace trace = new StackTrace(false);
            for (int i = 1; i < trace.FrameCount; i++)
            {
                MethodBase method = trace.GetFrame(i).GetMethod();
                if (method == null || method.DeclaringType == null) continue;
                Assembly asm = method.DeclaringType.Assembly;
                if (asm == self || asm.GetName().Name == "EditorFramework") continue;
                className = method.DeclaringType.FullName ?? "Unknown";
                methodName = method.Name ?? "Unknown";
                return;
            }
        }

        static bool ContainsAny(string value, string[] needles)
        {
            foreach (string n in needles)
                if (value.IndexOf(n, StringComparison.Ordinal) >= 0) return true;
            return false;
        }

        // The immediate caller of FileAccess.IsBuildExternal, EditorFramework included.
        static void FindImmediate(out string typeName, out string methodName)
        {
            typeName = "Unknown";
            methodName = "Unknown";
            Assembly self = typeof(Caller).Assembly;
            StackTrace trace = new StackTrace(false);
            for (int i = 1; i < trace.FrameCount; i++)
            {
                MethodBase method = trace.GetFrame(i).GetMethod();
                if (method == null || method.DeclaringType == null) continue;
                if (method.DeclaringType.Assembly == self) continue;
                if (method.DeclaringType.FullName == "EditorFramework.IO.FileAccess") continue;
                typeName = method.DeclaringType.FullName ?? "Unknown";
                methodName = method.Name ?? "Unknown";
                return;
            }
        }

        // Developer build everywhere except configuration code, which keeps the retail
        // behaviour: no Perforce, the retail settings dialog, the retail data path handling.
        // In Toolkit 4.1.1.6931813 that code is EditorFramework's own Configuration,
        // ConfigControl and FrameworkClass.UpdateConfigFromCmdLine, so the immediate caller
        // is what counts (the mod's original rule only looked outside EditorFramework).
        public static bool IsBuildExternal()
        {
            try
            {
                string type, method;
                FindImmediate(out type, out method);
                return ContainsAny(type, ExternalForCallers) || ContainsAny(method, ExternalForCallers);
            }
            catch (Exception)
            {
                return false;
            }
        }

        public static bool HasDeveloperPermissions()
        {
            try
            {
                string cls, method;
                Find(out cls, out method);
                return !ContainsAny(method, NoDevForMethods) && !ContainsAny(cls, NoDevForClasses);
            }
            catch (Exception)
            {
                return true;
            }
        }
    }
}
