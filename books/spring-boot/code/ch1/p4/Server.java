import java.io.PrintStream;
import java.net.ServerSocket;
import java.net.Socket;
import java.util.Scanner;

public class Server {
    public static void main(String[] args) throws Exception {
        ServerSocket door = new ServerSocket(8080);
        System.out.println("Lunchbox is waiting at port 8080...");
        Socket visitor = door.accept();
        Scanner in = new Scanner(visitor.getInputStream());
        while (in.hasNextLine()) {
            String line = in.nextLine();
            if (line.isEmpty()) {
                break;
            }
            System.out.println("Got: " + line);
        }
        String body = "Idli ₹30\nDosa ₹40\n";
        byte[] bytes = body.getBytes("UTF-8");
        PrintStream out = new PrintStream(visitor.getOutputStream(), true, "UTF-8");
        out.print("HTTP/1.1 200 OK\r\n");
        out.print("Content-Type: text/plain; charset=UTF-8\r\n");
        out.print("Content-Length: " + bytes.length + "\r\n");
        out.print("\r\n");
        out.print(body);
        out.flush();
        System.out.println("Sent " + body.length() + " characters as " + bytes.length + " bytes.");
        visitor.close();
        door.close();
    }
}
