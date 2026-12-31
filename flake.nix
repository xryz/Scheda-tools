{
  description = "Scheda internal tools — pinned benchmark environment";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-25.05";
    scheda-core = {
      url = "path:/opt/scheda-core";
      flake = false;
    };
  };

  outputs = { self, nixpkgs, scheda-core }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "aarch64-darwin" ];
      forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f (import nixpkgs { inherit system; }));
    in {
      packages = forAllSystems (pkgs:
        let
          python = pkgs.python312;
          schedaCoreSource = builtins.path { path = scheda-core; name = "scheda-core-source"; };
          scheda = python.pkgs.buildPythonApplication {
            pname = "scheda";
            version = "0.7.0b1";
            src = schedaCoreSource;
            format = "pyproject";
            nativeBuildInputs = [ pkgs.python312Packages.hatchling ];
            doCheck = false;
            pythonImportsCheck = [ ];
          };
        in {
          default = scheda;
        });

      devShells = forAllSystems (pkgs:
        let
          python = pkgs.python312;
          schedaCoreSource = builtins.path { path = scheda-core; name = "scheda-core-source"; };
          scheda = pkgs.python312.pkgs.buildPythonApplication {
            pname = "scheda";
            version = "0.7.0b1";
            src = schedaCoreSource;
            format = "pyproject";
            nativeBuildInputs = [ pkgs.python312Packages.hatchling ];
            doCheck = false;
            pythonImportsCheck = [ ];
          };
        in {
          default = pkgs.mkShell {
            packages = [ python scheda pkgs.uv ];
            shellHook = ''
              export SCHEDA_CORE_DIR=${schedaCoreSource}
              echo "Scheda bench shell — python $(python --version 2>&1); compiler: $(scheda --help | head -1)"
              echo "Software lock: bench/environment.json (compiler source hash)"
            '';
          };
        });
    };
}
