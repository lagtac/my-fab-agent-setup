{
  description = "Agent configuration and maintenance tooling";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = nixpkgs.legacyPackages.${system};
    in
    {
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
