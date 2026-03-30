import React from "react";
import { AppBar, Toolbar, Typography } from "@mui/material";
import ImageSearchIcon from "@mui/icons-material/ImageSearch";

export default function Header() {
  return (
    <AppBar position="static" color="primary">
      <Toolbar>
        <ImageSearchIcon sx={{ mr: 1 }} />
        <Typography variant="h6" fontWeight="bold">
          Image Classification Dashboard
        </Typography>
      </Toolbar>
    </AppBar>
  );
}
