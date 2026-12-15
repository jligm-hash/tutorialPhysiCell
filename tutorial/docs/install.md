# 1. Install PhysiCell

## Download the release

PhysiCell is distributed as a source archive on GitHub. These commands fetch **version
1.14.2** and unpack it next to your other source code:

```bash
mkdir -p ~/src && cd ~/src
curl -L -o PhysiCell_V.1.14.2.zip \
  https://github.com/MathCancer/PhysiCell/releases/download/1.14.2/PhysiCell_V.1.14.2.zip
unzip -q PhysiCell_V.1.14.2.zip
cd PhysiCell
cat VERSION.txt          # should print: 1.14.2
```

!!! tip "Where these commands come from"
    The URL follows the PhysiCell workshop setup script
    [`get_physicell.py`](https://github.com/physicell-training/ws2023/blob/main/setup/get_physicell.py),
    which resolves the latest release automatically. Here 1.14.2 is pinned explicitly so
    the tutorial stays reproducible.

## Prepare the compiler

PhysiCell is C++11 with OpenMP, so a **GNU GCC** (`g++`) is required. Pick your platform:

=== "macOS"

    Install the Homebrew packages, then point PhysiCell's `Makefile` at Homebrew's GNU
    compiler (Apple's `clang` rejects `-fopenmp`):

    ```bash
    brew install gcc imagemagick ffmpeg

    BREW=$(brew --prefix)
    GXX=$(basename "$(ls "$BREW"/bin/g++-[0-9]* | sort -V | tail -1)")
    echo "export PHYSICELL_CPP=$GXX" >> ~/.zshenv
    source ~/.zshenv
    echo "$PHYSICELL_CPP"     # e.g. g++-15
    ```

    ??? warning "If linking fails with `unsupported tapi file type '!tapi-tbd'`"
        Recent macOS SDKs ship linker stubs that the linker bundled with Homebrew GCC
        cannot parse. Wrap GCC so that it calls Apple's system linker (`/usr/bin/ld`):

        ```bash
        mkdir -p ~/.local/lib/physicell-ld ~/.local/bin
        ln -sf /usr/bin/ld ~/.local/lib/physicell-ld/ld

        GXX=$(basename "$(ls "$(brew --prefix)"/bin/g++-[0-9]* | sort -V | tail -1)")
        cat > "$HOME/.local/bin/$GXX-physicell" <<EOF
        #!/bin/bash
        exec "$(brew --prefix)/bin/$GXX" -B"\$HOME/.local/lib/physicell-ld" "\$@"
        EOF
        chmod +x "$HOME/.local/bin/$GXX-physicell"
        echo "export PHYSICELL_CPP=$GXX-physicell" >> ~/.zshenv
        source ~/.zshenv
        ```

        Make sure `~/.local/bin` is on your `PATH`, e.g. add
        `export PATH="$HOME/.local/bin:$PATH"` to `~/.zshenv`.

=== "Linux"

    ```bash
    # Debian / Ubuntu
    sudo apt-get update
    sudo apt-get install -y build-essential unzip curl imagemagick ffmpeg

    # Fedora
    # sudo dnf install -y gcc-c++ make unzip curl ImageMagick ffmpeg
    ```

    The default `g++` supports OpenMP, so no extra environment variable is needed.

=== "Windows"

    Use **WSL2 (Ubuntu)** and follow the Linux tab. Native builds are possible with
    MSYS2/MinGW — see the workshop's
    [Windows setup PDF](https://github.com/physicell-training/ws2023/blob/main/setup/PhysiCell_ws2023_Windows_setup.pdf).

ImageMagick and FFmpeg are optional — only used for preview images and movies at the end
of step 2.

That is all: **no PhysiCell configuration file is touched**.

Next: [build and run the default simulation](run.md).
