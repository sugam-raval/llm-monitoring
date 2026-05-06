import { AlertCircle, Database, Settings } from "lucide-react";
import { Card, CardContent } from "./card";

interface ErrorStateProps {
  title?: string;
  message?: string;
  type?: "config" | "connection" | "general";
  environment?: string;
}

export function ErrorState({
  title = "Something went wrong",
  message = "An error occurred while loading data",
  type = "general",
  environment,
}: ErrorStateProps) {
  const getIcon = () => {
    switch (type) {
      case "config":
        return <Settings className="h-16 w-16 text-orange-500" />;
      case "connection":
        return <Database className="h-16 w-16 text-red-500" />;
      default:
        return <AlertCircle className="h-16 w-16 text-red-500" />;
    }
  };

  const getColorClasses = () => {
    switch (type) {
      case "config":
        return "border-orange-200 bg-orange-50";
      case "connection":
        return "border-red-200 bg-red-50";
      default:
        return "border-red-200 bg-red-50";
    }
  };

  return (
    <div className="flex items-center justify-center min-h-[400px] p-6">
      <Card className={`max-w-md w-full ${getColorClasses()} border-2`}>
        <CardContent className="pt-6">
          <div className="flex flex-col items-center text-center space-y-4">
            {getIcon()}
            <div className="space-y-2">
              <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
              <p className="text-sm text-gray-600">{message}</p>
              {environment && (
                <p className="text-xs text-gray-500 mt-2">
                  Environment: <span className="font-mono font-semibold">{environment.toUpperCase()}</span>
                </p>
              )}
            </div>
            {type === "config" && (
              <div className="mt-4 p-4 bg-white rounded-lg border border-orange-200 text-left text-xs text-gray-700">
                <p className="font-semibold mb-2">To fix this issue:</p>
                <ol className="list-decimal list-inside space-y-1">
                  <li>Create or edit the <code className="bg-gray-100 px-1 rounded">.env</code> file</li>
                  <li>Add database credentials for {environment?.toUpperCase() || "this"} environment</li>
                  <li>Restart the backend server</li>
                  <li>Refresh this page</li>
                </ol>
              </div>
            )}
            {type === "connection" && (
              <div className="mt-4 p-4 bg-white rounded-lg border border-red-200 text-left text-xs text-gray-700">
                <p className="font-semibold mb-2">Troubleshooting:</p>
                <ul className="list-disc list-inside space-y-1">
                  <li>Check database credentials in .env file</li>
                  <li>Verify database server is running</li>
                  <li>Ensure network connectivity to database</li>
                  <li>Check firewall settings</li>
                </ul>
              </div>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
