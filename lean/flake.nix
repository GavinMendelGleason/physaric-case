{
  description = "Formal graph measures for the header-only Enron case";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  };

  outputs =
    { self, nixpkgs }:
    let
      lib = nixpkgs.lib;
      systems = [ "x86_64-linux" "aarch64-linux" ];
      forAllSystems = f: lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});

      mkLeanEnv =
        pkgs:
        let
          leanPackages = pkgs.leanPackages;
          lean = leanPackages.lean4;
          mathlib = leanPackages.mathlib;
          allDeps = [ mathlib ] ++ mathlib.passthru.allLeanDeps;

          overrides = pkgs.writeShellApplication {
            name = "graph-metrics-overrides";
            runtimeInputs = [ pkgs.coreutils pkgs.util-linux ];
            text = ''
              cache="''${XDG_CACHE_HOME:-$HOME/.cache}/graph-metrics/packages"
              mkdir -p "$cache/stamps"
              exec 9>"$cache/.lock"
              flock 9

              keep=" "
              ${lib.concatMapStringsSep "\n" (
                dep:
                let
                  store = "${dep}";
                in
                ''
                  dir="$cache/$(basename "${store}")"
                  keep="$keep $(basename "${store}") "
                  if [ ! -f "$cache/stamps/$(basename "${store}")" ] \
                    || [ "$(cat "$cache/stamps/$(basename "${store}")")" != "${store}" ]; then
                    rm -rf "$dir"
                    cp -r --reflink=auto "${store}" "$dir"
                    chmod -R u+w "$dir"
                    printf '%s\n' "${store}" > "$cache/stamps/$(basename "${store}")"
                  fi
                ''
              ) allDeps}

              for entry in "$cache"/*/; do
                [ -d "$entry" ] || continue
                case "$(basename "$entry")" in
                  stamps) continue ;;
                esac
                case "$keep" in
                  *" $(basename "$entry") "*) ;;
                  *) rm -rf "$entry" ;;
                esac
              done

              json="$cache/overrides.json"
              tmp="$json.tmp.$$"
              {
                printf '{"schemaVersion":"1.2.0","packages":['
                sep=""
                ${lib.concatMapStringsSep "\n" (
                  dep:
                  let
                    name = dep.passthru.lakePackageName;
                  in
                  ''
                    printf '%s{"type":"path","name":"${name}","inherited":false,"dir":"%s"}' \
                      "$sep" "$cache/$(basename "${dep}")"
                    sep=,
                  ''
                ) allDeps}
                printf ']}'
              } > "$tmp"
              mv "$tmp" "$json"
              printf '%s\n' "$json"
            '';
          };

          lake = pkgs.writeShellScriptBin "lake" ''
            if [ "''${1-}" = "--version" ]; then
              exec ${lean}/bin/lake "$@"
            fi
            exec ${lean}/bin/lake --packages=$(${overrides}/bin/graph-metrics-overrides) "$@"
          '';
        in
        { inherit lake lean mathlib allDeps; };
    in
    {
      devShells = forAllSystems (
        pkgs:
        let
          env = mkLeanEnv pkgs;
        in
        {
          default = pkgs.mkShell {
            name = "graph-metrics";
            packages = [ env.lean env.mathlib ] ++ env.allDeps ++ [
              env.lake
              pkgs.git
            ];
            shellHook = ''
              unset -f lake lean
              export PATH=${env.lake}/bin:$PATH
              export LAKE_NO_CACHE=1
              export CC=leanc
              printf 'graph-metrics: %s\n' "$(lean --version)"
            '';
          };
        }
      );

      packages = forAllSystems (pkgs: {
        default = self.devShells.${pkgs.system}.default;
        inherit (mkLeanEnv pkgs) lake;
      });
    };
}
