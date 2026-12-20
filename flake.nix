{
  description = "Agent configuration and maintenance tooling";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = nixpkgs.legacyPackages.${system};
      python = pkgs.python3;
    in
    {
      packages.${system} = {
        default = self.packages.${system}.fab;

        fab = python.pkgs.buildPythonPackage {
          pname = "fab";
          version = "0.1.0";
          src = ./.;
          pyproject = true;
          nativeBuildInputs = [ python.pkgs.setuptools ];
        };

        skills-audit = pkgs.writeShellApplication {
          name = "skills-audit";
          runtimeInputs = [ python ];
          text = ''
            exec "${python}/bin/python3" "${./scripts/skills_audit.py}" "$@"
          '';
        };
      };

      apps.${system} = {
        default = self.apps.${system}.fab;
        fab = {
          type = "app";
          program = "${self.packages.${system}.fab}/bin/fab";
          meta.description = "Compose and install agent artifacts into harness layouts";
        };
      };

      checks.${system} = {
        unit-tests = pkgs.runCommand "fab-unit-tests" { buildInputs = [ python ]; } ''
          set -e
          cd ${./.}
          ${python}/bin/python3 -m unittest discover -s tests -v
          mkdir -p "$out"
        '';

        skills-audit = pkgs.runCommand "fab-skills-audit" { buildInputs = [ python ]; } ''
          set -e
          cd ${./.}
          ${python}/bin/python3 scripts/skills_audit.py --check --root src/modules/skills
          mkdir -p "$out"
        '';
      };

      devShells.${system}.default = pkgs.mkShellNoCC {
        packages = with pkgs; [
          python3
          python3Packages.debugpy
          git
          gawk
          ripgrep
        ];

        # without this i get warnings comming from come from
        # Nix Bash/glibc not finding a locale archive on Debian.
        # They repeat because your PS1 runs three command substitutions
        # (time_for_bed, parse_git_branch, parse_git_status_pro), spawning a Nix Bash subshell each time — each prints setlocale warnings.
        shellHook = ''
          export LOCALE_ARCHIVE="${pkgs.glibcLocales}/lib/locale/locale-archive"
        '';
      };
    };

}
