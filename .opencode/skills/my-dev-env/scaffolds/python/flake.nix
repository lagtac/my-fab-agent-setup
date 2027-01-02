{
  description = "Python project dev shell (uv-managed)";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { nixpkgs, ... }:
    let
      system = "x86_64-linux";
      pkgs = nixpkgs.legacyPackages.${system};
    in
    {
      devShells.${system}.default = pkgs.mkShellNoCC {
        # Python is managed by uv, not nix; the shell only provides system tools.
        packages = with pkgs; [
          git
          gawk
          ripgrep
        ];

        shellHook = ''
          unset PYTHONPATH # uv owns Python; don't let nix site-packages leak in
          export LOCALE_ARCHIVE="${pkgs.glibcLocales}/lib/locale/locale-archive"
          uv sync
        '';
      };
    };
}
