from ui.app import App

def main():
    try:

        app = App()
        app.mainloop()
    except Exception as error:

        print("The program stopped because of a problem.")
        print("Error message:", error)
    finally:

        print("Program closed.")

if __name__ == "__main__":
    main()
