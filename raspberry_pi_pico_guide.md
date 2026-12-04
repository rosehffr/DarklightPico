# Coding a Raspberry Pi Pico

> **Note:** These instructions were written on macOS. If you use a
> different operating system, some settings or device names may differ.

## 1. Set up the Arduino IDE

These setup steps are only needed once to install the required
dependencies.

1.  Install and open the [Arduino
    IDE](https://www.arduino.cc/en/software).

2.  Open **Settings** (or **Preferences**).

3.  In **Additional Boards Manager URLs**, add the following URL:

    ``` text
    https://github.com/earlephilhower/arduino-pico/releases/download/global/package_rp2040_index.json
    ```

    This adds the Raspberry Pi Pico board package. Click **OK**.

4.  Open **Boards Manager** from the left sidebar (the small board
    icon).

5.  Search for `pico`.

6.  Find **Raspberry Pi Pico/RP2040** by Earle Philhower and install it.

## 2. Connect and upload code to the Pico

These steps can be repeated whenever you connect the Pico.

1.  In the Arduino IDE, select:

    **Tools → Board → Raspberry Pi RP2040 Boards → Raspberry Pi Pico**

2.  Connect the Pico to your computer using USB.

3.  If the Pico does not appear:

    -   Hold down the **BOOTSEL** button.
    -   While holding it, connect the Pico to your computer.
    -   Release the button once it is connected. It should appear as a
        drive.

    > **Important:** BOOTSEL resets the Pico. The instructions note that
    > code previously uploaded to it will be wiped out.

4.  Select the Pico under **Tools → Port**. The device name may vary. On
    the author's Mac, it appeared as `UF2 Board`.

5.  Click **Sketch → Upload**.

6.  The code should now run on the Raspberry Pi Pico.

## 3. Use the previous undergraduate's code

After completing the setup above:

1.  Change the selected port to the Pico's serial device. In the
    original instructions, the example port was:

    ``` text
    /dev/cu.usbmodem1101
    ```

    The device list showed several connected RP2040-compatible boards,
    so your port name may be different. Select the entry corresponding
    to your Pico.

2.  Open **Tools → Serial Monitor**.

This allows you to make selections and use the built-in user interface
through a terminal.

A graphical user interface (GUI) is also being developed to make the
code easier to use and to provide built-in help about the available
options.

## 4. Useful reminders

-   Whenever you change the code, **save it and upload it to the Pico
    again**.
-   The original instructions say to use **BOOTSEL** to reset the Pico
    each time you re-upload.
-   After uploading the code, select the newly available device. Its
    name may be a long device identifier and can vary between computers.

## 5. Run the Python GUI

These instructions apply to the GUI before it has been packaged as a
standalone executable.

1.  Connect the Pico using the instructions in [Connect and upload code
    to the Pico](#2-connect-and-upload-code-to-the-pico).

2.  **Close the Arduino IDE Serial Monitor** before starting the Python
    GUI.

    > The Arduino IDE Serial Monitor and the Python GUI cannot use the
    > serial connection at the same time. Use one or the other.

3.  Make sure you have the latest version of `darklight_gui.py`.

4.  Open a terminal. The original instructions use the terminal in
    Visual Studio Code, which also makes it convenient to edit the UI.

5.  Run:

    ``` bash
    python3 darklight_gui.py
    ```

6.  The GUI should appear after approximately two seconds. You can then
    start using it.
