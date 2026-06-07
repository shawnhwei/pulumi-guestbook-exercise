{
  pkgs ? import <nixpkgs> { },
}:

pkgs.mkShell {
  packages = with pkgs; [
    python314
    python314Packages.pip
    pipenv
    pulumi
    pulumiPackages.pulumi-python
  ];

  shellHook = ''
    export PIPENV_PYTHON=${pkgs.python314}/bin/python
    if [ -z "$PIPENV_ACTIVE" ]; then
      exec pipenv shell
    fi
  '';
}
