import java.net.ServerSocket;

public class CheckPort {
    public static void main(String[] args) {
        int port = 8080;
        try {
            ServerSocket test = new ServerSocket(port);
            test.close();
            System.out.println("PASS: port " + port + " is free. You can start Lunchbox.");
        } catch (Exception e) {
            System.out.println("FAIL: port " + port + " is taken: " + e.getMessage());
            System.out.println("Stop the program using it, or start Lunchbox on another port.");
        }
    }
}
