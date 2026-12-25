{
  description = "ClearText internal tools — pinned benchmark environment";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-25.05";
    cleartext-core = {
      url = "path:/opt/cleartext-core";
      flake = false;
    };
  };

  outputs = { self, nixpkgs, cleartext-core }:
    let
      system = "x86_64-linux";
      pkgs = import nixpkgs { inherit system; };
      python = pkgs.python312;
      cleartextCoreSource = builtins.path { path = cleartext-core; name = "cleartext-core-source"; };
      cleartext = python.pkgs.buildPythonApplication {
        pname = "cleartext";
        version = "0.7.0b1";
        src = cleartextCoreSource;
        format = "pyproject";
        nativeBuildInputs = [ pkgs.python312Packages.hatchling ];
        doCheck = false;
        pythonImportsCheck = [ ];
      };
    in {
      packages.${system}.default = cleartext;

      devShells.${system}.default = pkgs.mkShell {
        packages = [ python cleartext pkgs.uv ];
        shellHook = ''
          export CLEARTEXT_CORE_DIR=${cleartextCoreSource}
          echo "ClearText bench shell — python $(python --version 2>&1); compiler: $(cleartext --help | head -1)"
          echo "Software lock: bench/environment.json (compiler source hash)"
        '';
      };
    };
}
