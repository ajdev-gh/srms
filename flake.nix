{
  description = "Student Record Management System (SRMS)";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-parts.url = "github:hercules-ci/flake-parts";
  };

  outputs = inputs@{ flake-parts, ... }:
    flake-parts.lib.mkFlake { inherit inputs; } {
      systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];

      perSystem = { pkgs, ... }:
        let
          pythonEnv = pkgs.python3.withPackages (ps: with ps; [
            platformdirs
            pyinstaller
            tkinter
          ]);
        in
        {
          devShells.default = pkgs.mkShell {
            packages = [
              pythonEnv
              pkgs.ruff
            ];
          };

          packages.default = pkgs.stdenv.mkDerivation {
            pname = "srms";
            version = "0.1.0";
            src = ./.;

            nativeBuildInputs = [
              pythonEnv
              pkgs.makeWrapper
            ];

            buildPhase = ''
              runHook preBuild
              export HOME="$TMPDIR"
              pyinstaller \
                --noconfirm \
                --onefile \
                --windowed \
                --name srms \
                --paths . \
                src/__main__.py
              runHook postBuild
            '';

            installPhase = ''
              runHook preInstall
              mkdir -p "$out/bin"
              cp dist/srms "$out/bin/srms"
              chmod +x "$out/bin/srms"
              runHook postInstall
            '';
          };
        };
    };
}
