{
  description = "awesome-osu-dev development environment";
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs, ... }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" ];
      forAll = nixpkgs.lib.genAttrs systems;
      env = system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
          python = pkgs.python312.withPackages (ps: [ ps.jsonschema ]);
          browserPython = pkgs.python312.withPackages (ps: [ ps.jsonschema ps.playwright ]);
          common = [ pkgs.nodejs_22 pkgs.git ];
        in {
          shell = pkgs.mkShell {
            packages = [ python pkgs.gh ] ++ common;
          };
          browserShell = pkgs.mkShell {
            packages = [ browserPython pkgs.gh ] ++ common;
            PLAYWRIGHT_BROWSERS_PATH = "${pkgs.playwright-driver.browsers-chromium}";
            PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS = "1";
          };
          check = pkgs.runCommand "awesome-osu-dev-check" {
            nativeBuildInputs = [ python ] ++ common;
          } ''
            cp -R ${self}/. source
            chmod -R u+w source
            cd source
            python scripts/verify.py
            touch "$out"
          '';
        };
    in {
      devShells = forAll (system: { default = (env system).shell; browser = (env system).browserShell; });
      checks = forAll (system: { registry = (env system).check; });
    };
}
