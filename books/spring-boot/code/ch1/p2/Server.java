import java.net.ServerSocket;
import java.net.Socket;
import java.util.Scanner;

public class Server {
    public static void main(String[] args) throws Exception {
        ServerSocket door = new ServerSocket(8080);
        System.out.println("Lunchbox is waiting at port 8080...");
        Socket visitor = door.accept();
        Scanner in = new Scanner(visitor.getInputStream());
        int number = 1;
        while (in.hasNextLine()) {
            String line = in.nextLine();
            if (line.isEmpty()) {
                break;
            }
            System.out.println(number + ": " + line);
            number++;
        }
        System.out.println("(blank line: the request is over)");
        visitor.close();
        door.close();
    }
}
