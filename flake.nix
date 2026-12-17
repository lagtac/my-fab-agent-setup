{
  description = "Agent configuration and maintenance tooling";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      systems = [
        "x86_64-linux"
        "aarch64-linux"
      ];
      forAllSystems = nixpkgs.lib.genAttrs systems;
    in
    {
      devShells = forAllSystems (
        system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
        in
        {
          default = pkgs.mkShell {
            packages = with pkgs; [
              python3
              git
              gawk
              ripgrep
            ];
          };
        }
      );

      packages = forAllSystems (
        system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
        in
        {
          skills-audit = pkgs.writeShellApplication {
            name = "skills-audit";
            runtimeInputs = [ pkgs.python3 ];
            text = ''
              exec python3 ${./scripts/skills_audit.py} "$@"
            '';
          };
          default = self.packages.${system}.skills-audit;
        }
      );

      apps = forAllSystems (system: {
        skills-audit = {
          type = "app";
          program = "${self.packages.${system}.skills-audit}/bin/skills-audit";
          meta.description = "Audit the global skill corpus";
        };
        default = self.apps.${system}.skills-audit;
      });

      checks = forAllSystems (
        system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
        in
        {
          tests = pkgs.runCommand "tests" { nativeBuildInputs = [ pkgs.python3 ]; } ''
            cp -r ${pkgs.lib.cleanSource ./.} source
            chmod -R +w source
            cd source
            python3 -m unittest discover -s tests -v
            touch $out
          '';

          skills-audit = pkgs.runCommand "skills-audit" { nativeBuildInputs = [ pkgs.python3 ]; } ''
            cp -r ${pkgs.lib.cleanSource ./.} source
            chmod -R +w source
            cd source
            python3 scripts/skills_audit.py --check --root src/skills
            touch $out
          '';

          config-drift = pkgs.runCommand "config-drift" { nativeBuildInputs = [ pkgs.python3 ]; } ''
            cp -r ${pkgs.lib.cleanSource ./.} source
            chmod -R +w source
            cd source
            python3 scripts/build_config.py --check
            touch $out
          '';
        }
      );

      formatter = forAllSystems (system: nixpkgs.legacyPackages.${system}.nixfmt);
    };
}
