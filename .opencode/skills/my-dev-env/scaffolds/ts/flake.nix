{
  description = "TypeScript project dev shell (pnpm-managed)";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { nixpkgs, ... }:
    let
      system = "x86_64-linux";
      pkgs = nixpkgs.legacyPackages.${system};
    in
    {
      devShells.${system}.default = pkgs.mkShellNoCC {
        # Node is managed by the JS toolchain, not nix; the shell only provides system tools.
        packages = with pkgs; [
          git
          gawk
          ripgrep
        ];

        shellHook = ''
          unset NODE_PATH # pnpm owns node_modules; don't let nix leak them in
          export LOCALE_ARCHIVE="${pkgs.glibcLocales}/lib/locale/locale-archive"
          pnpm install
        '';
      };
    };
}
