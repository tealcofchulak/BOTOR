// BOTOR Toolkit unlock patcher. Rewrites a handful of method bodies in the pinned
// Toolkit's own EditorFramework.dll (Mono.Cecil). See README.md in this folder.
//
// Usage: Patcher.exe <stock EditorFramework.dll> <BotorToolkitUnlock.dll> <output dll> <toolkit dir>
// The Toolkit dir is only used to resolve EditorFramework's references while writing.
using System;
using System.Collections.Generic;
using System.Linq;
using Mono.Cecil;
using Mono.Cecil.Cil;

static class Patcher
{
    static int patched;

    static MethodDefinition One(TypeDefinition type, string name)
    {
        List<MethodDefinition> hits = type.Methods.Where(m => m.Name == name).ToList();
        if (hits.Count != 1)
            throw new Exception(type.FullName + "::" + name + ": expected exactly 1 method, found " + hits.Count);
        if (!hits[0].HasBody)
            throw new Exception(type.FullName + "::" + name + " has no body");
        return hits[0];
    }

    static void Replace(MethodDefinition m, params Instruction[] code)
    {
        int before = m.Body.Instructions.Count;
        m.Body.Instructions.Clear();
        m.Body.ExceptionHandlers.Clear();
        m.Body.Variables.Clear();
        ILProcessor il = m.Body.GetILProcessor();
        foreach (Instruction i in code) il.Append(i);
        patched++;
        Console.WriteLine("  patched " + m.DeclaringType.Name + "::" + m.Name + " (" + before + " -> " + code.Length + " instructions)");
    }

    static Instruction Ret() { return Instruction.Create(OpCodes.Ret); }

    static int Main(string[] args)
    {
        if (args.Length != 4)
        {
            Console.Error.WriteLine("usage: Patcher <stock dll> <helper dll> <output dll> <toolkit dir>");
            return 2;
        }
        try
        {
            DefaultAssemblyResolver resolver = new DefaultAssemblyResolver();
            resolver.AddSearchDirectory(args[3]);
            ReaderParameters rp = new ReaderParameters { ReadingMode = ReadingMode.Immediate, InMemory = true, AssemblyResolver = resolver };
            AssemblyDefinition asm = AssemblyDefinition.ReadAssembly(args[0], rp);
            ModuleDefinition mod = asm.MainModule;
            if (asm.Name.Name != "EditorFramework")
                throw new Exception("input is not EditorFramework (" + asm.Name.Name + ")");
            if (mod.AssemblyReferences.Any(r => r.Name == "BotorToolkitUnlock"))
                throw new Exception("input is already patched");

            AssemblyDefinition helper = AssemblyDefinition.ReadAssembly(args[1], rp);
            TypeDefinition caller = helper.MainModule.GetType("BotorToolkitUnlock.Caller");
            if (caller == null) throw new Exception("helper type BotorToolkitUnlock.Caller not found");
            MethodReference isExternal = mod.ImportReference(One(caller, "IsBuildExternal"));
            MethodReference hasDev = mod.ImportReference(One(caller, "HasDeveloperPermissions"));

            TypeDefinition fa = mod.GetType("EditorFramework.IO.FileAccess");
            TypeDefinition ws = mod.GetType("EditorFramework.Services.WorkflowService");
            if (fa == null || ws == null) throw new Exception("FileAccess or WorkflowService type not found");

            // Developer build everywhere, except for callers the helper keeps "external".
            Replace(One(fa, "get_IsBuildExternal"), Instruction.Create(OpCodes.Call, isExternal), Ret());
            Replace(One(fa, "set_IsBuildExternal"), Ret());
            Replace(One(fa, "HasDeveloperPermissions"), Instruction.Create(OpCodes.Call, hasDev), Ret());
            // No restricted or ignored folders: vanilla modules and levels become writable.
            Replace(One(fa, "Setup"), Ret());
            Replace(One(fa, "AddRestrictedFolder"), Ret());
            Replace(One(fa, "AddIgnoredFolder"), Ret());
            Replace(One(fa, "IsRestrictedFile"), Instruction.Create(OpCodes.Ldc_I4_0), Ret());
            // Level, dialogue and story editing allowed in every workflow.
            Replace(One(ws, "IsFullLevelEditingAllowed"), Instruction.Create(OpCodes.Ldc_I4_1), Ret());
            Replace(One(ws, "IsDialogAndStoryEditingAllowed"), Instruction.Create(OpCodes.Ldc_I4_1), Ret());

            asm.Write(args[2]);
            Console.WriteLine("ok: " + patched + " methods patched");
            return 0;
        }
        catch (Exception e)
        {
            Console.Error.WriteLine("PATCH FAILED: " + e.Message);
            return 1;
        }
    }
}
