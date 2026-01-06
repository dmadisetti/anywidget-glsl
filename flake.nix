{
  description = "Marimo Nix runner utilities - minimal, configurable environments for marimo scripts";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    pyproject-nix = {
      url = "github:pyproject-nix/pyproject.nix";
      inputs.nixpkgs.follows = "nixpkgs";
    };
    uv2nix = {
      url = "github:pyproject-nix/uv2nix";
      inputs.nixpkgs.follows = "nixpkgs";
      inputs.pyproject-nix.follows = "pyproject-nix";
    };
    pyproject-build-systems = {
      url = "github:pyproject-nix/build-system-pkgs";
      inputs.nixpkgs.follows = "nixpkgs";
      inputs.pyproject-nix.follows = "pyproject-nix";
    };
    marimo = {
      url = "github:marimo-team/marimo";
      flake = false;
    };
  };

  outputs = { self, nixpkgs, pyproject-nix, uv2nix, pyproject-build-systems, marimo }:
    let
      # Base preset configurations
      basePresets = {
        base = {
          deps = [];
          features = [];
          description = "Minimal marimo environment";
        };
        molab = {
          deps = [ "ffmpeg" ];
          features = [ "lsp" ];
          description = "Configuration similar to that on molab.";
        };
      };

      modeDeps = {
        script = [];
        notebook = [ "nodejs" ];
        app = [ ];
      };

      # Load marimo's pyproject.toml for optional dependencies
      project = pyproject-nix.lib.project.loadPyproject {
        projectRoot = marimo;
      };

    in {
      lib = {
        # Main function: Create marimo environment with system deps and features
        moEnv = {
          deps ? [],           # Additional system dependencies beyond preset
          features ? [],       # Marimo optional features: lsp, sql, mcp
          base ? "base",       # Preset: base|ml|viz|bio|data
          python ? "python313",
          mode ? "notebook",   # script|notebook|app
          check ? false,       # Run marimo check and fail if non-zero
          script ? null,       # Script path (required when uv2nix=true)
        }:
          let
            hasuv2nix = script != null;
            system = builtins.currentSystem;
            pkgs = nixpkgs.legacyPackages.${system};

            # Merge preset with custom config
            preset = basePresets.${base} or basePresets.base;
            allDeps = preset.deps ++ deps ++ (modeDeps.${mode} or []);
            allFeatures = preset.features ++ features;

            # Map string names to actual packages
            sysPkgs = map (name: pkgs.${name}) allDeps;

            # Dynamically load feature dependency specs from pyproject.toml
            featureDepSpecs = builtins.concatMap (feature:
              let
                # Check if feature exists in optional-dependencies
                optDeps = project.dependencies.extras or {};
                hasFeature = builtins.hasAttr feature optDeps;
                depsList =
                  if hasFeature
                  then optDeps.${feature}
                  else builtins.throw "Feature '${feature}' not found in pyproject.toml optional-dependencies.";
              in depsList
            ) allFeatures;

            # Build Python environment with marimo + optional features (for non-uv2nix mode)
            pythonEnv = pkgs.${python}.withPackages (ps: [
              ps.uv
            ] ++ featureDepSpecs);

            # Build uv2nix environment (when script with lockfile is provided)
            uv2nixPythonEnv = if hasuv2nix then
              let
                loadedScript = uv2nix.lib.scripts.loadScript {
                  script = script;
                };

                overlay = loadedScript.mkOverlay {
                  sourcePreference = "wheel";  # Prefer binary wheels for faster builds
                };

                pythonSet = pkgs.callPackage pyproject-nix.build.packages {
                  python = pkgs.${python};
                };

                finalPythonSet = pythonSet.overrideScope (
                  pkgs.lib.composeManyExtensions [
                    pyproject-build-systems.overlays.default
                    overlay
                  ]
                );

                # Script environment with locked dependencies
                scriptEnv = loadedScript.mkVirtualEnv {
                  pythonSet = finalPythonSet;
                };

                # Resolve feature packages from finalPythonSet and create environment
                featureEnv = if featureDepSpecs != [] then
                  finalPythonSet.python.withPackages (ps: featureDepSpecs)
                else null;

              in if featureEnv != null then
                # Combine environments, preferring scriptEnv for conflicts
                pkgs.buildEnv {
                  name = "${loadedScript.name}-env";
                  paths = [ scriptEnv featureEnv ];
                  pathsToLink = [ "/lib" ];  # Only link lib, not bin
                  postBuild = ''
                    # Link python binary from scriptEnv only
                    ln -s ${scriptEnv}/bin $out/bin
                  '';
                }
              else scriptEnv
            else null;


            # Wrapper that runs marimo with mode and optional check
            marimoWrapper = pkgs.writeShellScriptBin "monix" ''
              set -euo pipefail

              # Export library paths for Rust linker
              ${pkgs.lib.concatMapStringsSep "\n" (pkg: ''
                export LIBRARY_PATH="${pkg}/lib:''${LIBRARY_PATH:-}"
              '') sysPkgs}

              DEFAULT_MODE="${mode}"
              RUN_CHECK="${if check then "true" else "false"}"
              MARIMO="${if hasuv2nix then "${uv2nixPythonEnv}/bin/marimo" else "uvx marimo"}"
              SCRIPT="${if hasuv2nix then "${uv2nixPythonEnv}/bin/python" else "uv run --script"}"

              # Run marimo check if enabled
              if [ "$RUN_CHECK" = "true" ]; then
                $MARIMO check "$@" || exit $?
              fi

              SANDBOX_FLAG="${if hasuv2nix then "--no-sandbox" else "--sandbox"}"

              # Execute based on mode
              if [ "$DEFAULT_MODE" = "script" ]; then
                exec $SCRIPT "$@"
              elif [ "$DEFAULT_MODE" = "app" ]; then
                exec $MARIMO run $SANDBOX_FLAG "$@"
              elif [ "$DEFAULT_MODE" = "notebook" ]; then
                exec $MARIMO edit $SANDBOX_FLAG "$@"
              else
                echo "Unknown mode: $DEFAULT_MODE" >&2
                exit 1
              fi
            '';

          in pkgs.buildEnv {
            name = "marimo-nix-env";
            paths = [ (if hasuv2nix then uv2nixPythonEnv else pythonEnv) marimoWrapper ] ++ sysPkgs;
          };
      };

      # Export presets as a reference
      inherit basePresets;
    };
}
